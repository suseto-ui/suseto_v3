import os
import time
from flask import Flask, g
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config
from app.models.core import db, AppSetting, User

migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'core.login'
login_manager.login_message = "Pro přístup do této sekce se musíte přihlásit."
login_manager.login_message_category = "warning"

settings_cache = {}
cache_last_updated = 0
CACHE_TTL = 300

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.before_request
    def load_dynamic_settings():
        global settings_cache, cache_last_updated
        if time.time() - cache_last_updated > CACHE_TTL:
            try:
                settings = AppSetting.query.all()
                settings_cache = {s.key: s.value for s in settings}
                cache_last_updated = time.time()
            except Exception:
                pass
        g.settings = settings_cache

    @app.before_request
    def load_active_scan():
        from flask import session
        from app.models.core import ScanHistory

        scan_id = session.get('active_scan_id')
        if scan_id:
            g.active_scan = ScanHistory.query.get(scan_id)
        else:
            g.active_scan = None

        # Tvá existující logika pro dynamická nastavení
        global settings_cache, cache_last_updated
        if time.time() - cache_last_updated > CACHE_TTL:
            try:
                settings = AppSetting.query.all()
                settings_cache = {s.key: s.value for s in settings}
                cache_last_updated = time.time()
            except Exception:
                pass
        g.settings = settings_cache

    # Zde probíhá správná registrace Blueprintů s přesným odsazením
    from app.blueprints.core.routes import bp as core_bp
    from app.blueprints.admin.routes import bp as admin_bp
    from app.blueprints.scanner.routes import bp as scanner_bp
    from app.blueprints.edu.routes import bp as edu_bp
    from app.blueprints.legacylab import bp as legacylab_bp
    app.register_blueprint(legacylab_bp)
    app.register_blueprint(core_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(scanner_bp)
    app.register_blueprint(edu_bp)

    return app