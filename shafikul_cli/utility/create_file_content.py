from rich.console import Console
from . import helper_function as Hfn
     
console = Console()

def file_inside_content(file_name: str, project_version):
    console.print("[bold magenta]Creating File: [/] " + file_name )
    if file_name == '.env':
        Hfn.env(file_name)

    if file_name == '.env.example':
        Hfn.env_example(file_name)

    if file_name == '.gitignore':
        Hfn.gitignore(file_name)
    
    if file_name == 'requirements.txt':
        Hfn.requirements(file_name)
    
    if file_name == 'README.md':
        Hfn.readme(file_name)

    if file_name == 'main.py':
        Hfn.mainfile(file_name)
    
    if file_name == 'config/app.py':
        Hfn.config_app(file_name)
    
    if file_name == 'app/database/database.py':
        Hfn.database(file_name)
    
    if file_name == 'app/models/__init__.py':
        Hfn.models_init(file_name)
    
    if file_name == 'app/models/users.py':
        Hfn.models_user(file_name)

    # Router Files
    if file_name == 'router/api/__init__.py':
        Hfn.api_init(file_name)

    if file_name == 'router/api/users.py':
        Hfn.api_user_route(file_name)
    
    if file_name == 'router/web/__init__.py':
        Hfn.web_init(file_name)
    
    if file_name == 'router/web/auth.py':
        Hfn.web_auth_route(file_name)
    
    if file_name == 'router/web/error.py':
        Hfn.web_error_route(file_name)
    
    if file_name == 'router/web/public.py':
        Hfn.web_public_route(file_name)

    if file_name == 'utility/helper_function.py':
        Hfn.helper_function(file_name)

    if file_name == 'templates/layouts/main.html':
        Hfn.main_layout(file_name, project_version)
    
    if file_name == 'templates/layouts/auth.html':
        Hfn.auth_layout(file_name, project_version)
    
    if file_name == 'templates/pages/public/index.html':
        Hfn.index(file_name)
    
    if file_name == 'templates/pages/error/notfound.html':
        Hfn.notfound(file_name)
    
    if file_name == 'templates/pages/authenticated/dashboard.html':
        Hfn.dashboard(file_name)
    
    if file_name == 'templates/pages/auth/login.html':
        Hfn.login(file_name)
    
    if file_name == 'templates/pages/auth/registater.html':
        Hfn.registater(file_name)

    if file_name == 'static/images/favicon.ico':
        Hfn.static_logo(file_name)
    
    if file_name == 'static/images/icon.png':
        Hfn.static_icon(file_name)
    
    # if file_name == 'main':
    #     pass
    