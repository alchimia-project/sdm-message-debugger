"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: July 2025
Editor(s): Petri Kannisto
"""

import mycode


def main_function():

    # This entry point uses Flask development server.
    # For development only!
    # In deployments, use Gunicorn instead.

    try:
        app = mycode.create_app()
        # For some reason, port 8001 did not work although supposedly free...
        app.run(port=2880, host='0.0.0.0', debug=True)
    except Exception as e:
        print(f"Failed to run the application: {e}")


if __name__ == '__main__':
    main_function()
