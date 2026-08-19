import os
from flask import Blueprint, request, jsonify, current_app, g, render_template
from werkzeug.utils import secure_filename
from app.services.decoder import DecoderFactory
from app.models.core import db, ScanHistory
bp = Blueprint('scanner', __name__, url_prefix='/scanner')

@bp.route('/standard')
def standard_view():
    """Zobrazení UI pro Standardní rychlé skenování."""
    return render_template('scanner/standard.html')

@bp.route('/interactive')
def interactive_view():
    """Zobrazení UI pro Interaktivní rozklad kódu."""
    return render_template('scanner/interactive.html')

@bp.route('/generator')
def generator_view():
    """Zobrazení UI pro generování kódů (Workbench)."""
    return render_template('scanner/generator.html')

@bp.route('/process', methods=['POST'])
def process_code():
    """Hlavní API endpoint pro příjem obrázků z klienta."""
    if 'image' not in request.files:
        return jsonify({"status": "error", "message": "Chybí obrázek v požadavku."}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({"status": "error", "message": "Nevybrán soubor."}), 400

    mode = request.form.get('mode', 'standard')

    filename = secure_filename(file.filename)
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    # 1. Zpracování přes oddělenou Service vrstvu
    decoder = DecoderFactory.get_decoder(mode)
    result = decoder.process(filepath)

    # 2. Aplikace dynamických nastavení aplikace (Toggles)
    ip_addr = request.remote_addr if g.settings.get('log_ip_address') == 'true' else None

    saved_filepath = filepath
    if g.settings.get('save_scan_images') == 'false':
        try:
            os.remove(filepath)
            saved_filepath = None
        except OSError:
            pass

    # 3. Zápis do databáze (pokud je zápis cesty None, loguje se jen text/json výsledek)
    history_record = ScanHistory(
        engine_used=mode,
        image_path=saved_filepath,
        result_data=str(result),
        ip_address=ip_addr
    )
    db.session.add(history_record)
    db.session.commit()

    return jsonify(result)

@bp.route('/scanner/activate/<int:scan_id>')
def set_active_scan(scan_id):
    scan = ScanHistory.query.get_or_404(scan_id)
    session['current_active_scan'] = scan.id
    session['current_active_scan_data'] = scan.result_data
    session.modified = True
    return redirect(request.referrer or url_for('core.index'))

@bp.route('/scanner/clear-stack')
def clear_active_scans():
    session.pop('active_scans', None)
    session.pop('current_active_scan', None)
    session.pop('current_active_scan_data', None)
    return redirect(request.referrer or url_for('core.index'))