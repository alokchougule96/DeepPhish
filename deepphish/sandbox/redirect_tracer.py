"""
Dynamic Sandbox & Redirect Tracer
Executes URLs inside a Playwright Chromium headless sandbox.
Traces multi-hop HTTP and client-side JavaScript redirects, scans DOM for credential harvesting indicators,
and captures full-page viewport screenshots.
"""

import base64
from urllib.parse import urlparse
from typing import List, Tuple, Dict, Any, Optional
from playwright.sync_api import sync_playwright, Browser, Page, Response, Route, Request, Error as PlaywrightError
from deepphish.schemas.scan import RedirectHop, DOMIndicators
from deepphish.config import DECEPTIVE_TITLE_KEYWORDS
from core.security import is_ip_private_or_blocked


class SandboxResult:
    def __init__(self, initial_url: str):
        self.initial_url: str = initial_url
        self.terminal_url: str = initial_url
        self.redirect_chain: List[RedirectHop] = []
        self.dom_indicators: DOMIndicators = DOMIndicators()
        self.screenshot_base64: Optional[str] = None
        self.error_message: Optional[str] = None


class DynamicSandboxTracer:
    def __init__(self, timeout_ms: int = 15000):
        self.timeout_ms = timeout_ms

    def trace_and_inspect(self, initial_url: str) -> SandboxResult:
        """
        Launches Playwright headless Chromium, traces HTTP & JS redirects,
        inspects terminal page DOM, and captures base64 viewport screenshot.
        """
        result = SandboxResult(initial_url)
        clean_url = initial_url.strip()
        if not clean_url.startswith(("http://", "https://")):
            clean_url = "https://" + clean_url

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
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
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                    viewport={"width": 1280, "height": 800},
                    accept_downloads=False
                )
                
                page = context.new_page()

                # SSRF Protection: Block internal, loopback, and metadata network routes
                def handle_route(route: Route, request: Request):
                    req_url = request.url.lower()
                    parsed = urlparse(req_url)
                    hostname = parsed.hostname or ""
                    if hostname in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or is_ip_private_or_blocked(hostname):
                        route.abort("blockedbyclient")
                        return
                    route.continue_()

                page.route("**/*", handle_route)

                # Track HTTP Response Redirect Chain
                response_hops: List[Dict[str, Any]] = []

                def on_response(response: Response):
                    try:
                        status = response.status
                        if 300 <= status <= 399:
                            location = response.headers.get("location")
                            response_hops.append({
                                "url": response.url,
                                "status": status,
                                "location": location
                            })
                    except Exception:
                        pass

                page.on("response", on_response)

                try:
                    # Navigate with wait_until='domcontentloaded'
                    response = page.goto(clean_url, timeout=self.timeout_ms, wait_until="domcontentloaded")
                    page.wait_for_timeout(1500)  # Allow client-side JS redirects to settle

                    result.terminal_url = page.url

                    # Build Redirect Chain from HTTP responses and initial URL
                    step_idx = 1
                    current_url = clean_url
                    domain_initial = urlparse(clean_url).hostname or clean_url

                    result.redirect_chain.append(
                        RedirectHop(
                            step=step_idx,
                            url=current_url,
                            status_code=response.status if response else 200,
                            domain=domain_initial,
                            redirect_type="HTTP"
                        )
                    )

                    for hop_data in response_hops:
                        step_idx += 1
                        hop_url = hop_data.get("url", "")
                        hop_domain = urlparse(hop_url).hostname or hop_url
                        result.redirect_chain.append(
                            RedirectHop(
                                step=step_idx,
                                url=hop_url,
                                status_code=hop_data.get("status"),
                                domain=hop_domain,
                                redirect_type="HTTP"
                            )
                        )

                    # If final browser URL differs from last hop, record JS/Client redirect hop
                    final_browser_url = page.url
                    last_hop_url = result.redirect_chain[-1].url if result.redirect_chain else clean_url
                    if final_browser_url.rstrip("/") != last_hop_url.rstrip("/"):
                        step_idx += 1
                        final_domain = urlparse(final_browser_url).hostname or final_browser_url
                        result.redirect_chain.append(
                            RedirectHop(
                                step=step_idx,
                                url=final_browser_url,
                                status_code=200,
                                domain=final_domain,
                                redirect_type="JavaScript / Meta-Refresh"
                            )
                        )

                    # Inspect DOM on terminal page
                    result.dom_indicators = self._inspect_dom(page, result.terminal_url)

                    # Capture Full Viewport Screenshot
                    screenshot_bytes = page.screenshot(type="png", full_page=False)
                    result.screenshot_base64 = base64.b64encode(screenshot_bytes).decode("utf-8")

                except PlaywrightError as pe:
                    result.error_message = f"Playwright navigation error: {pe.message}"
                    result.terminal_url = page.url if page.url else clean_url
                except Exception as ex:
                    result.error_message = f"Sandbox execution error: {str(ex)}"
                    result.terminal_url = clean_url

                context.close()
                browser.close()

        except Exception as global_ex:
            result.error_message = f"Browser sandbox initialization failed: {str(global_ex)}"
            if not result.redirect_chain:
                domain = urlparse(clean_url).hostname or clean_url
                result.redirect_chain.append(
                    RedirectHop(
                        step=1,
                        url=clean_url,
                        status_code=None,
                        domain=domain,
                        redirect_type="HTTP"
                    )
                )

        return result

    def _inspect_dom(self, page: Page, terminal_url: str) -> DOMIndicators:
        """
        Scans DOM tree of terminal page for credential harvesting indicators.
        """
        indicators = DOMIndicators()
        try:
            terminal_domain = urlparse(terminal_url).hostname or ""
            if terminal_domain.startswith("www."):
                terminal_domain = terminal_domain[4:]

            # 1. Page Title
            title = page.title()
            indicators.page_title = title.strip() if title else ""
            title_lower = indicators.page_title.lower()

            # Check deceptive title keywords
            for kw in DECEPTIVE_TITLE_KEYWORDS:
                if kw in title_lower:
                    indicators.has_deceptive_title = True
                    break

            # 2. Input Fields Inspection (<input type="password">, sensitive fields)
            password_inputs = page.locator("input[type='password']").count()
            if password_inputs > 0:
                indicators.has_password_input = True
                indicators.sensitive_inputs_found.append("password")

            # Check other sensitive input types / names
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

            # 3. Form Action Targets Inspection
            forms = page.locator("form").all()
            for form in forms:
                try:
                    action = form.get_attribute("action")
                    if action and action.strip() and not action.startswith(("#", "javascript:")):
                        action_url = action.strip()
                        # Resolve relative action URLs against terminal URL
                        if action_url.startswith("/"):
                            action_domain = terminal_domain
                        else:
                            parsed_act = urlparse(action_url)
                            action_domain = parsed_act.hostname or terminal_domain

                        if action_domain.startswith("www."):
                            action_domain = action_domain[4:]

                        # Check if form action points to an off-domain target
                        if action_domain and action_domain != terminal_domain and terminal_domain not in action_domain:
                            indicators.has_off_domain_form = True
                            if action_url not in indicators.off_domain_form_actions:
                                indicators.off_domain_form_actions.append(action_url)
                except Exception:
                    continue

        except Exception as e:
            pass

        return indicators


def run_sync_sandbox_trace(initial_url: str, timeout_ms: int = 15000) -> SandboxResult:
    """
    Synchronous wrapper for running the Playwright sandbox tracer.
    """
    tracer = DynamicSandboxTracer(timeout_ms=timeout_ms)
    return tracer.trace_and_inspect(initial_url)
