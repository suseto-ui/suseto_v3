from flask import Blueprint, render_template

bp = Blueprint('edu', __name__, url_prefix='/edu')

@bp.route('/gs1-128')
def gs1_128():
    """Zástupná stránka pro teoretický popis technologie Z-BOX/Zásilkovna."""
    return render_template('edu/gs1_128.html')

@bp.route('/hardware-testing')
def hardware_testing():
    """Zástupná stránka pro popis GPIO testování přes Flipper Zero."""
    return render_template('edu/hardware_testing.html')