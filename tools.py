import requests
from langchain_core.tools import tool
from tenacity import retry, stop_after_attempt, wait_exponential

def make_currency_conversion_tool(api_key: str | None):
    @tool(parse_docstring=True)
    def get_currency_conversion(
        base_code: str,
        target_code: str,
        amount: float | None = None) -> dict:
        """Realiza la conversión entre dos monedas usando la API de exchangerate-api.com.

        Args:
            base_code: Código ISO 4217 de la moneda de origen (ej: USD, EUR, ARS).
            target_code: Código ISO 4217 de la moneda de destino (ej: UYU, BRL, GBP).
            amount: Cantidad a convertir. Si se omite, retorna solo la tasa de cambio.
        """
        if not api_key:
            return {"error": "EXCHANGERATE_API_KEY no configurada."}

        amount_path = f"/{amount}" if amount is not None else ""
        url = f"https://v6.exchangerate-api.com/v6/{api_key}/pair/{base_code}/{target_code}{amount_path}"

        @retry(
            stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8),
        )
        def _call() -> dict:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()

        try:
            return _call()
        except Exception as e:
            return {"error": f"Error en la conversión {base_code}->{target_code}: {e}"}

    return get_currency_conversion

def build_tools(api_key: str | None) -> list:
    return [make_currency_conversion_tool(api_key)]

