from flask import Flask, jsonify
import requests
from functools import lru_cache
import os

app = Flask(__name__)

# Currency conversion rates (you can use a real API or hardcoded rates)
# For production, use a real currency API like exchangerate-api.com or fixer.io
EXCHANGE_RATES = {
    'USD': 1.0,      # Base currency
    'INR': 83.12,    # 1 USD = 83.12 INR
    'EUR': 0.85,     # 1 USD = 0.85 EUR
    'GBP': 0.73,     # 1 USD = 0.73 GBP
    'JPY': 110.50,   # 1 USD = 110.50 JPY
    'AUD': 1.35,     # 1 USD = 1.35 AUD
    'CAD': 1.25,     # 1 USD = 1.25 CAD
    'CHF': 0.92,     # 1 USD = 0.92 CHF
    'CNY': 6.45,     # 1 USD = 6.45 CNY
}

# Alternative: Use a real-time API (uncomment to use)
@lru_cache(maxsize=128)
def get_exchange_rate_from_api(from_currency, to_currency):
    """
    Fetch real-time exchange rates from an API
    You can use exchangerate-api.com or any other free API
    """
    try:
        # Example using exchangerate-api.com (free tier available)
        api_key = os.getenv('EXCHANGE_RATE_API_KEY', '')
        if api_key:
            url = f"https://v6.exchangerate-api.com/v6/{api_key}/pair/{from_currency}/{to_currency}"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get('conversion_rate')
    except Exception as e:
        print(f"Error fetching exchange rate: {e}")
    return None


def convert_currency(from_currency, to_currency, amount):
    """
    Convert currency using predefined rates
    """
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()
    
    # Check if currencies are supported
    if from_currency not in EXCHANGE_RATES:
        return None, f"Currency '{from_currency}' not supported"
    if to_currency not in EXCHANGE_RATES:
        return None, f"Currency '{to_currency}' not supported"
    
    # Convert to USD first, then to target currency
    usd_amount = amount / EXCHANGE_RATES[from_currency]
    result = usd_amount * EXCHANGE_RATES[to_currency]
    
    return round(result, 2), None


@app.route('/', methods=['GET'])
def home():
    """
    Home endpoint with API documentation
    """
    return jsonify({
        'message': 'Currency Converter API',
        'version': '1.0',
        'endpoints': {
            'convert': '/<from_currency>/<to_currency>/<amount>',
            'health': '/health',
            'supported_currencies': '/currencies'
        },
        'example': '/Dollar/INR/12',
        'supported_currencies': list(EXCHANGE_RATES.keys())
    })


@app.route('/health', methods=['GET'])
def health():
    """
    Health check endpoint for load balancer
    """
    return jsonify({
        'status': 'healthy',
        'service': 'currency-converter'
    }), 200


@app.route('/currencies', methods=['GET'])
def supported_currencies():
    """
    Get list of supported currencies
    """
    return jsonify({
        'supported_currencies': list(EXCHANGE_RATES.keys()),
        'count': len(EXCHANGE_RATES)
    })


@app.route('/<from_currency>/<to_currency>/<amount>', methods=['GET'])
def currency_converter(from_currency, to_currency, amount):
    """
    Convert currency endpoint
    Example: /Dollar/INR/12 or /USD/INR/12
    """
    try:
        # Parse amount
        amount_value = float(amount)
        if amount_value < 0:
            return jsonify({
                'error': 'Amount must be a positive number'
            }), 400
        
        # Handle common currency names
        currency_mapping = {
            'DOLLAR': 'USD',
            'RUPEE': 'INR',
            'EURO': 'EUR',
            'POUND': 'GBP',
            'YEN': 'JPY'
        }
        
        from_curr = currency_mapping.get(from_currency.upper(), from_currency.upper())
        to_curr = currency_mapping.get(to_currency.upper(), to_currency.upper())
        
        # Convert currency
        result, error = convert_currency(from_curr, to_curr, amount_value)
        
        if error:
            return jsonify({
                'error': error,
                'supported_currencies': list(EXCHANGE_RATES.keys())
            }), 400
        
        # Return response in the requested format
        return jsonify({
            'from': from_curr,
            'to': to_curr,
            'amount': amount_value,
            'result': result
        }), 200
        
    except ValueError:
        return jsonify({
            'error': 'Invalid amount. Please provide a valid number.'
        }), 400
    except Exception as e:
        return jsonify({
            'error': f'An error occurred: {str(e)}'
        }), 500


@app.errorhandler(404)
def not_found(error):
    """
    Handle 404 errors
    """
    return jsonify({
        'error': 'Endpoint not found',
        'message': 'Please use the format: /<from_currency>/<to_currency>/<amount>',
        'example': '/Dollar/INR/12'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """
    Handle 500 errors
    """
    return jsonify({
        'error': 'Internal server error',
        'message': 'Something went wrong on the server'
    }), 500


if __name__ == '__main__':
    # For development
    app.run(host='0.0.0.0', port=5000, debug=True)

