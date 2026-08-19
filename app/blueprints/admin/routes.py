import re
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required
from app.models.core import db, AppSetting, ScanHistory, SemanticMask

bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.route('/masks')
def masks_view():
    """Zobrazení přehledu aktivních sémantických masek."""
    masks = SemanticMask.query.all()
    return render_template('admin/masks.html', masks=masks)

@bp.route('/scanner/clear-context')
@login_required
def clear_active_scan():
    session.pop('active_scan_id', None)
    session.pop('active_scan_data', None)
    session.pop('active_scan_image', None)
    flash("Aktivní kontext skenu byl zrušen.", "info")
    return redirect(request.referrer or url_for('admin.dashboard'))

@bp.route('/masks/add', methods=['POST'])
def add_mask():
    """Validace a uložení nové Regex masky."""
    name = request.form.get('name')
    regex_pattern = request.form.get('regex_pattern')

    if name and regex_pattern:
        try:
            # Ověření, zda je zadaný řetězec validní Regex
            re.compile(regex_pattern)
            new_mask = SemanticMask(name=name, regex_pattern=regex_pattern)
            db.session.add(new_mask)
            db.session.commit()
            flash('Sémantická maska úspěšně přidána.', 'success')
        except re.error:
            flash('Chyba: Zadaný regulární výraz není platný.', 'danger')

    return redirect(url_for('admin.masks_view'))

@bp.route('/masks/delete/<int:mask_id>', methods=['POST'])
def delete_mask(mask_id):
    """Odstranění existující masky z DB."""
    mask = SemanticMask.query.get_or_404(mask_id)
    db.session.delete(mask)
    db.session.commit()
    flash('Maska odstraněna.', 'success')
    return redirect(url_for('admin.masks_view'))

@bp.route('/')
@login_required
def dashboard():
    # Zobrazení posledních 20 skenů z historie
    recent_scans = ScanHistory.query.order_by(ScanHistory.timestamp.desc()).limit(20).all()
    return render_template('admin/dashboard.html', scans=recent_scans)

@bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        key = request.form.get('key')
        val = request.form.get('value')

        setting = AppSetting.query.get(key)
        if setting:
            setting.value = val
            db.session.commit()
            return jsonify({"status": "success", "key": key, "new_value": val})

        return jsonify({"status": "error", "message": "Klíč nenalezen"}), 404

    all_settings = AppSetting.query.all()
    return render_template('admin/settings.html', settings=all_settings)