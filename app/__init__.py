from flask import Flask, render_template_string
from flask_cors import CORS

from .config import Config
from .extensions import db, migrate, login_manager

_INDEX_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RecipeShare API</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Segoe UI', system-ui, sans-serif;
      background: #0f1117;
      color: #e2e8f0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 2rem;
    }
    .card {
      background: #1a1d27;
      border: 1px solid #2d3148;
      border-radius: 16px;
      padding: 2.5rem 3rem;
      max-width: 680px;
      width: 100%;
      box-shadow: 0 8px 40px rgba(0,0,0,0.4);
    }
    .badge {
      display: inline-block;
      background: #22c55e22;
      color: #22c55e;
      border: 1px solid #22c55e55;
      border-radius: 999px;
      padding: 3px 12px;
      font-size: 0.75rem;
      font-weight: 600;
      letter-spacing: 0.05em;
      margin-bottom: 1rem;
    }
    h1 {
      font-size: 2rem;
      font-weight: 700;
      background: linear-gradient(135deg, #818cf8, #c084fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin-bottom: 0.5rem;
    }
    .subtitle {
      color: #94a3b8;
      font-size: 0.95rem;
      margin-bottom: 2rem;
    }
    h2 {
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #64748b;
      margin-bottom: 0.75rem;
    }
    .endpoint {
      display: flex;
      align-items: baseline;
      gap: 0.75rem;
      padding: 0.6rem 0.9rem;
      border-radius: 8px;
      margin-bottom: 0.4rem;
      background: #12151f;
      font-size: 0.875rem;
      transition: background 0.15s;
    }
    .endpoint:hover { background: #1e2235; }
    .method {
      font-weight: 700;
      font-size: 0.7rem;
      letter-spacing: 0.05em;
      min-width: 46px;
      text-align: center;
      padding: 2px 6px;
      border-radius: 4px;
    }
    .get  { background: #1d4ed822; color: #60a5fa; border: 1px solid #1d4ed844; }
    .post { background: #15803d22; color: #4ade80; border: 1px solid #15803d44; }
    .del  { background: #b91c1c22; color: #f87171; border: 1px solid #b91c1c44; }
    .path { color: #e2e8f0; font-family: 'Cascadia Code', 'Fira Code', monospace; }
    .desc { color: #64748b; font-size: 0.8rem; margin-left: auto; }
    .section { margin-bottom: 1.75rem; }
    .divider { border: none; border-top: 1px solid #2d3148; margin: 1.5rem 0; }
    .footer { color: #475569; font-size: 0.78rem; text-align: center; margin-top: 1.5rem; }
  </style>
</head>
<body>
  <div class="card">
    <div class="badge">&#x25CF; Server Running</div>
    <h1>RecipeShare API</h1>
    <p class="subtitle">Flask + SQLAlchemy backend with session-based authentication.</p>

    <div class="section">
      <h2>Authentication — /auth</h2>
      <div class="endpoint">
        <span class="method post">POST</span>
        <span class="path">/auth/register</span>
        <span class="desc">Create a new account</span>
      </div>
      <div class="endpoint">
        <span class="method post">POST</span>
        <span class="path">/auth/login</span>
        <span class="desc">Log in &amp; receive session cookie</span>
      </div>
      <div class="endpoint">
        <span class="method post">POST</span>
        <span class="path">/auth/logout</span>
        <span class="desc">End the current session &#x1F512;</span>
      </div>
    </div>

    <div class="section">
      <h2>Recipes — /api</h2>
      <div class="endpoint">
        <span class="method get">GET</span>
        <span class="path">/api/recipes</span>
        <span class="desc">List all recipes (public)</span>
      </div>
      <div class="endpoint">
        <span class="method get">GET</span>
        <span class="path">/api/recipes/&lt;id&gt;</span>
        <span class="desc">Get one recipe (public)</span>
      </div>
      <div class="endpoint">
        <span class="method post">POST</span>
        <span class="path">/api/recipes</span>
        <span class="desc">Create recipe &#x1F512; login required</span>
      </div>
      <div class="endpoint">
        <span class="method del">DELETE</span>
        <span class="path">/api/recipes/&lt;id&gt;</span>
        <span class="desc">Delete own recipe &#x1F512; login required</span>
      </div>
    </div>

    <hr class="divider" />
    <p class="footer">Use Postman or curl to interact with the API &mdash; session cookies are required for protected routes.</p>
  </div>
</body>
</html>
"""


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    CORS(app, origins=["http://localhost:3000", "http://localhost:3001"], supports_credentials=True)
    app.config.from_object(Config)

    # Allow tests (or other callers) to override config before extensions bind
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    # Flask-Login setup
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    from .routes import main_bp
    app.register_blueprint(main_bp, url_prefix="/api")

    from .auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")

    # Root landing page — visible in the browser at http://127.0.0.1:5000/
    @app.route("/")
    def index():
        return render_template_string(_INDEX_HTML)

    return app


# Flask-Login needs this to reload a user from the session
@login_manager.user_loader
def load_user(user_id: str):
    from .models import User
    return User.query.get(int(user_id))

