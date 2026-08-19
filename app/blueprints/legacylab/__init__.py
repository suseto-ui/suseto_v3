from flask import Blueprint

bp = Blueprint('legacylab', __name__, url_prefix='/legacylab')

from . import routes