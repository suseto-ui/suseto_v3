import re
from flask import render_template, request, Response
from . import bp

@bp.route('/')
def index_view():
    """Zobrazení UI pro LegacyLab."""
    return render_template('legacylab/index.html')

@bp.route('/generate_nfc', methods=['POST'])
def generate_nfc():
    """Generátor .nfc payloadu pro Flipper Zero. Odesílá přímo soubor ke stažení."""
    uid_input = request.form.get('uid', 'DE AD BE EF').strip().upper()
    
    # Validace a čištění HEX formátu (musí být 4 bajty oddělené mezerou)
    # Očekávaný vstup např. DE AD BE EF nebo DEADBEEF
    clean_uid = uid_input.replace(":", "").replace(" ", "")
    if re.match(r"^[0-9A-F]{8}$", clean_uid):
        # Naformátování do 00 00 00 00
        uid_formatted = " ".join([clean_uid[i:i+2] for i in range(0, 8, 2)])
    else:
        # Fallback při chybném vstupu
        uid_formatted = "DE AD BE EF"

    # Flipper Zero vyžaduje striktní LF konce řádků a prázdný řádek na konci
    nfc_content = (
        "Filetype: Flipper NFC device\n"
        "Version: 4\n"
        "# Custom payload generován v Suseto AIDC\n"
        "Device type: Mifare Classic 1K\n"
        "UID: {uid}\n"
        "ATQA: 04 00\n"
        "SAK: 08\n"
        "\n"
    ).format(uid=uid_formatted)
    
    return Response(
        nfc_content,
        mimetype="text/plain",
        headers={"Content-disposition": "attachment; filename=payload.nfc"}
    )