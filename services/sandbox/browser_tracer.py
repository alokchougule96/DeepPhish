import base64
from urllib.parse import urlparse
from typing import List, Dict, Any, Optional
from playwright.sync_api import sync_playwright, Browser, Page, Response, Route, Request, Error as PlaywrightError

from config.settings import settings
from core.exceptions import SandboxExecutionError
from core.logging import logger
from core.security import is_ip_private_or_blocked
from api.v1.schemas import RedirectHop, DOMIndicators


class BrowserTraceResult:
    def __init__(self, initial_url: str):
        self.initial_url: str = initial_url
        self.terminal_url: str = initial_url
        self.redirect_chain: List[RedirectHop] = []
        self.dom_indicators: DOMIndicators = DOMIndicators()
        self.screenshot_base64: Optional[str] = None
        self.aborted_requests: List[str] = []


class PlaywrightBrowserTracer:
    def __init__(self, timeout_ms: Optional[int] = None):
        self.timeout_ms = timeout_ms or settings.PLAYWRIGHT_TIMEOUT_MS

    def trace_url(self, target_url: str) -> BrowserTraceResult:
        clean_url = target_url.strip()
        if not clean_url.startswith(("http://", "https://")):
            clean_url = "https://" + clean_url

        result = BrowserTraceResult(clean_url)
        playwright_obj = None
        browser = None
        context = None

        try:
            playwright_obj = sync_playwright().start()
            browser = playwright_obj.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-accelerated-2d-canvas",
                    "--disable-gpu",
                ]
            )

            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                viewport={
                    "width": settings.PLAYWRIGHT_VIEWPORT_WIDTH,
                    "height": settings.PLAYWRIGHT_VIEWPORT_HEIGHT
                },
                accept_downloads=False
            )

            page = context.new_page()

            def handle_route(route: Route, request: Request):
                req_url = request.url.lower()
                parsed = urlparse(req_url)
                hostname = parsed.hostname or ""

                # SSRF Protection inside Sandbox
                if hostname in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or is_ip_private_or_blocked(hostname):
                    logger.warning("Aborting SSRF / internal request in sandbox", extra={"context": {"url": request.url}})
                    result.aborted_requests.append(request.url)
                    route.abort("blockedbyclient")
                    return

                # Block dangerous binary downloads
                parsed_path = parsed.path
                if any(parsed_path.endswith(ext) for ext in settings.BLOCKED_EXTENSIONS):
                    logger.warning("Aborting dangerous binary download request", extra={"context": {"url": request.url}})
                    result.aborted_requests.append(request.url)
                    route.abort("blockedbyclient")
                    return

                route.continue_()

            page.route("**/*", handle_route)

            response_hops: List[Dict[str, Any]] = []

            def on_response(response: Response):
                try:
                    status_code = response.status
                    if 300 <= status_code <= 399:
                        response_hops.append({
                            "url": response.url,
                            "status": status_code,
                            "location": response.headers.get("location")
                        })
                except Exception:
                    pass

            page.on("response", on_response)

            try:
                response = page.goto(clean_url, timeout=self.timeout_ms, wait_until="domcontentloaded")
                page.wait_for_timeout(1000)

                result.terminal_url = page.url

                step_idx = 1
                initial_domain = urlparse(clean_url).hostname or clean_url
                result.redirect_chain.append(
                    RedirectHop(
                        step=step_idx,
                        url=clean_url,
                        status_code=response.status if response else 200,
                        domain=initial_domain,
                        redirect_type="HTTP"
                    )
                )

                for hop in response_hops:
                    step_idx += 1
                    hop_url = hop.get("url", "")
                    hop_domain = urlparse(hop_url).hostname or hop_url
                    result.redirect_chain.append(
                        RedirectHop(
                            step=step_idx,
                            url=hop_url,
                            status_code=hop.get("status"),
                            domain=hop_domain,
                            redirect_type="HTTP"
                        )
                    )

                final_url = page.url
                last_url = result.redirect_chain[-1].url if result.redirect_chain else clean_url
                if final_url.rstrip("/") != last_url.rstrip("/"):
                    step_idx += 1
                    final_domain = urlparse(final_url).hostname or final_url
                    result.redirect_chain.append(
                        RedirectHop(
                            step=step_idx,
                            url=final_url,
                            status_code=200,
                            domain=final_domain,
                            redirect_type="JavaScript / Meta-Refresh"
                        )
                    )

                result.dom_indicators = self._audit_dom(page, result.terminal_url)

                screenshot_bytes = page.screenshot(type="png", full_page=False)
                result.screenshot_base64 = base64.b64encode(screenshot_bytes).decode("utf-8")

            except PlaywrightError as pe:
                logger.warning("Playwright navigation notice", extra={"context": {"error": pe.message}})
                result.terminal_url = page.url if page.url else clean_url
            except Exception as ex:
                logger.error("Sandbox navigation error", extra={"context": {"error": str(ex)}})
                result.terminal_url = clean_url

        except Exception as ex:
            logger.error("Sandbox execution failed", extra={"context": {"error": str(ex)}})
            raise SandboxExecutionError(f"Sandbox execution error: {str(ex)}")

        finally:
            if context:
                try:
                    context.close()
                except Exception:
                    pass
            if browser:
                try:
                    browser.close()
                except Exception:
                    pass
            if playwright_obj:
                try:
                    playwright_obj.stop()
                except Exception:
                    pass

        return result

    def _audit_dom(self, page: Page, terminal_url: str) -> DOMIndicators:
        indicators = DOMIndicators()
        try:
            terminal_domain = urlparse(terminal_url).hostname or ""
            if terminal_domain.startswith("www."):
                terminal_domain = terminal_domain[4:]

            title = page.title()
            indicators.page_title = title.strip() if title else ""
            title_lower = indicators.page_title.lower()

            for kw in settings.DECEPTIVE_KEYWORDS:
                if kw in title_lower:
                    indicators.has_deceptive_title = True
                    break

            password_count = page.locator("input[type='password']").count()
            if password_count > 0:
                indicators.has_password_input = True
                indicators.sensitive_inputs_found.append("password")

            inputs = page.locator("input").all()
            for inp in inputs:
                try:
                    inp_type = (inp.get_attribute("type") or "").lower()
                    inp_name = (inp.get_attribute("name") or "").lower()
                    inp_id = (inp.get_attribute("id") or "").lower()
                    placeholder = (inp.get_attribute("placeholder") or "").lower()

                    combined = f"{inp_type} {inp_name} {inp_id} {placeholder}"
                    if "ssn" in combined or "social security" in combined:
                        if "ssn" not in indicators.sensitive_inputs_found:
                            indicators.sensitive_inputs_found.append("ssn")
                    if "card" in combined or "credit" in combined or "cvv" in combined:
                        if "credit_card" not in indicators.sensitive_inputs_found:
                            indicators.sensitive_inputs_found.append("credit_card")
                    if "email" in combined or inp_type == "email":
                        if "email" not in indicators.sensitive_inputs_found:
                            indicators.sensitive_inputs_found.append("email")
                except Exception:
                    continue

            forms = page.locator("form").all()
            for form in forms:
                try:
                    action = form.get_attribute("action")
                    if action and action.strip() and not action.startswith(("#", "javascript:")):
                        action_url = action.strip()
                        if action_url.startswith("/"):
                            action_domain = terminal_domain
                        else:
                            parsed_act = urlparse(action_url)
                            action_domain = parsed_act.hostname or terminal_domain

                        if action_domain.startswith("www."):
                            action_domain = action_domain[4:]

                        if action_domain and action_domain != terminal_domain and terminal_domain not in action_domain:
                            indicators.has_off_domain_form = True
                            if action_url not in indicators.off_domain_form_actions:
                                indicators.off_domain_form_actions.append(action_url)
                except Exception:
                    continue

        except Exception as e:
            logger.warning("DOM audit warning", extra={"context": {"error": str(e)}})

        return indicators


def run_sync_browser_trace(target_url: str, timeout_ms: Optional[int] = None) -> BrowserTraceResult:
    tracer = PlaywrightBrowserTracer(timeout_ms=timeout_ms)
    return tracer.trace_url(target_url)
