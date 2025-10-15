"""
File creator: Petri Kannisto, VDEh-Betriebsforschungsinstitut (BFI)
File created: April 2025
Editor(s): Petri Kannisto
"""

"""
TODO-later: Should rather set up Nginx or similar to serve static files in production.
See https://stackoverflow.com/questions/12800862/how-to-make-django-serve-static-files-with-gunicorn 
"""

import flask
import os


static_file_server_bp = flask.Blueprint('static_file_server_bp', __name__, template_folder='../')


@static_file_server_bp.route('static/<folder>/<filename>', methods=['GET'])
def static_file_server(folder: str, filename: str):

    # !!!!!!!!!!!!!
    # Please note! No login required for these resources!
    # !!!!!!!!!!!!!

    filepath = os.path.join(os.getcwd(), "mycode", "frontend", "static", folder, filename)

    if os.path.isfile(filepath):
        return flask.send_file(filepath)
    
    flask.abort(404)
    