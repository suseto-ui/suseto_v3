import sys
import os

# Přidání kořenového adresáře do sys.path pro možnost importu app
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.core import db, User, AppSetting

app = create_app()

with app.app_context():
    # Vytvoření všech tabulek definovaných v modelech
    db.create_all()
    
    # 1. Vytvoření výchozího admina (pokud neexistuje)
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin')
        admin.set_password('admin123') # POZNÁMKA: V produkci okamžitě změnit!
        db.session.add(admin)
        print("Uživatel 'admin' vytvořen.")
        
    # 2. Vytvoření výchozích přepínačů (Toggles) pro dynamickou administraci
    default_settings = {
        'save_scan_images': ('true', 'Povolit ukládání nahraných snímků kódů na server'),
        'log_ip_address': ('false', 'Ukládat IP adresy uživatelů u historie skenů')
    }
    
    for key, (val, desc) in default_settings.items():
        if not AppSetting.query.get(key):
            setting = AppSetting(key=key, value=val, description=desc)
            db.session.add(setting)
            print(f"Nastavení '{key}' přidáno.")
            
    db.session.commit()
    print("Databáze úspěšně inicializována.")