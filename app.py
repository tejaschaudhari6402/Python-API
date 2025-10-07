from flask import Flask, request, jsonify
import json
import sys
from io import StringIO
import traceback

app = Flask(__name__)

@app.route('/execute', methods=['POST'])
def execute():
    try:
        # Get the script from request body
        data = request.get_json()
        
        if not data or 'script' not in data:
            return jsonify({
                'error': 'Missing "script" field in request body'
            }), 400
        
        script = data['script']
        
        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = captured_stdout = StringIO()
        
        try:
            # Create a namespace for script execution
            namespace = {}
            
            # Execute the script
            exec(script, namespace)
            
            # Check if main() function exists
            if 'main' not in namespace:
                return jsonify({
                    'error': 'Script must contain a main() function'
                }), 400
            
            # Call main() and capture result
            result = namespace['main']()
            
            # Get stdout content
            stdout_content = captured_stdout.getvalue()
            
            # Validate that result is JSON-serializable
            try:
                json.dumps(result)
            except (TypeError, ValueError):
                return jsonify({
                    'error': 'main() function must return a JSON-serializable object'
                }), 400
            
            # Return successful response
            return jsonify({
                'result': result,
                'stdout': stdout_content
            }), 200
            
        except Exception as e:
            # Capture execution errors
            error_trace = traceback.format_exc()
            return jsonify({
                'error': f'Script execution failed: {str(e)}',
                'traceback': error_trace
            }), 400
            
        finally:
            # Restore stdout
            sys.stdout = old_stdout
            
    except Exception as e:
        return jsonify({
            'error': f'Request processing failed: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)