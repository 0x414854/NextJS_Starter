import os
import shutil
import subprocess
from shadePy import Colors

# Creer dossier API => api
# Creer le dossier DATA => data (products)
# repondre au question automatiquement (creation projet nextjs)
# Ajouter framer-motion

GREEN, RED, BRIGHT_GREY, YELLOW, RESET = (
    Colors.GREEN, Colors.RED, Colors.BRIGHTGREY,
    Colors.YELLOW, Colors.RESET
)

def run_nextjs_project(project_name, target_dir):
    """Crée un projet Next.js avec npx"""
    subprocess.run(["npx", "create-next-app@latest", project_name], check=True)
    return os.path.join(target_dir, project_name)


def clean_app_and_public(app_dir, public_dir):
    """Supprime favicon.ico et fichiers inutiles dans public"""
    favicon = os.path.join(app_dir, "favicon.ico")
    if os.path.exists(favicon):
        os.remove(favicon)
        print("🗑️ favicon.ico supprimé")

    page_css = os.path.join(app_dir, "page.module.css")
    if os.path.exists(page_css):
        os.remove(page_css)
        print("🗑️ page.module.css supprimé dans app/")

    to_remove = ["file.svg", "globe.svg", "next.svg", "vercel.svg", "window.svg"]
    for f in to_remove:
        f_path = os.path.join(public_dir, f)
        if os.path.exists(f_path):
            os.remove(f_path)
            print(f"🗑️ {f} supprimé de public/")

    for d in ["icons", "images", "logo"]:
        os.makedirs(os.path.join(public_dir, d), exist_ok=True)
        print(f"📁 Dossier public/{d} créé")

def setup_root_folders(root_dir):
    """Crée les dossiers racine supplémentaires : api, lib"""
    folders = ["api", "lib"]
    for folder in folders:
        folder_path = os.path.join(root_dir, folder)
        os.makedirs(folder_path, exist_ok=True)
        print(f"📁 Dossier {folder}/ créé à la racine")


def setup_i18n(app_dir, root_dir, files_content_i18n_dir):
    """Configure i18n : [locale], messages, fichiers i18n"""
    locale_dir = os.path.join(app_dir, "[locale]")
    os.makedirs(locale_dir, exist_ok=True)
    print("🌍 Dossier app/[locale] créé")

    for f in ["page.js", "layout.js", "globals.css"]:
        old_path = os.path.join(app_dir, f)
        if os.path.exists(old_path):
            shutil.move(old_path, os.path.join(locale_dir, f))
            print(f"📦 {f} déplacé dans app/[locale]/")

    langs_input = input("🌐 Entrez les langues (ex: fr,en,it) : ")
    languages = [l.strip() for l in langs_input.split(",") if l.strip()]
    if not languages:
        languages = ["fr"]

    default_input = input(f"Langue par défaut (ex: {languages[0]}) : ").strip()
    default_locale = default_input if default_input in languages else languages[0]

    messages_dir = os.path.join(root_dir, "messages")
    os.makedirs(messages_dir, exist_ok=True)
    for lang in languages:
        with open(os.path.join(messages_dir, f"{lang}.json"), "w") as f:
            f.write("{}")
        print(f"📄 messages/{lang}.json créé")

    i18n_dir = os.path.join(root_dir, "i18n")
    os.makedirs(i18n_dir, exist_ok=True)

    with open(os.path.join(files_content_i18n_dir, "navigation.txt"), "r", encoding="utf-8") as f:
        navigation_content = f.read()
    with open(os.path.join(files_content_i18n_dir, "request.txt"), "r", encoding="utf-8") as f:
        request_content = f.read()

    locales_array = ", ".join([f'"{l}"' for l in languages])
    routing_content = f"""import {{ defineRouting }} from "next-intl/routing";

export const routing = defineRouting({{
  locales: [{locales_array}],
  defaultLocale: "{default_locale}",
}});
"""

    files = {
        "navigation.js": navigation_content,
        "routing.js": routing_content,
        "request.js": request_content
    }
    for fname, content in files.items():
        with open(os.path.join(i18n_dir, fname), "w", encoding="utf-8") as f:
            f.write(content)
        print(f"📄 i18n/{fname} créé")

    return locale_dir, languages, default_locale


def setup_styles(root_dir, app_dir):
    """Crée styles/ et sous-dossiers"""
    styles_dir = os.path.join(root_dir, "styles")
    os.makedirs(styles_dir, exist_ok=True)
    for sub in ["header", "footer", "content", "page"]:
        os.makedirs(os.path.join(styles_dir, sub), exist_ok=True)
    return styles_dir


def setup_components(app_dir):
    """Crée app/components avec sous-dossiers"""
    comp_dir = os.path.join(app_dir, "components")
    os.makedirs(comp_dir, exist_ok=True)
    for sub in ["header", "footer", "content", "mail"]:
        os.makedirs(os.path.join(comp_dir, sub), exist_ok=True)
    print("📁 components/ avec sous-dossiers créé")

def add_favicon(public_dir, file_content_dir):
    """
    Copie favicon.ico depuis file_content_dir vers le dossier public de Next.js.
    """
    favicon_src = os.path.join(file_content_dir, "favicon.ico")
    favicon_dest = os.path.join(public_dir, "favicon.ico")

    if os.path.exists(favicon_src):
        shutil.copy(favicon_src, favicon_dest)
        print(f"✨ favicon.ico ajouté dans {favicon_dest}")
    else:
        print("⚠️ favicon.ico introuvable dans file_content_dir")


def clear_files(files):
    """Vide le contenu des fichiers listés"""
    for file_path in files:
        if os.path.exists(file_path):
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("")
            print(f"🗑️ Contenu de {file_path} supprimé")


def write_files(file_mapping):
    """
    Écrit le contenu des fichiers selon un mapping:
    file_mapping = { destination_path: source_file_path }
    """
    for dest, src in file_mapping.items():
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(src, "r", encoding="utf-8") as f:
            content = f.read()
        with open(dest, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✨ {src} écrit dans {dest}")


def setup_next_config(root_dir, file_content_dir):
    src = os.path.join(file_content_dir, "nextConfig.txt")
    dest = os.path.join(root_dir, "next.config.mjs")
    write_files({dest: src})
    print("🌍 next.config.mjs mis à jour")


def setup_middleware(root_dir, files_content_i18n_dir):
    src = os.path.join(files_content_i18n_dir, "middleware.txt")
    dest = os.path.join(root_dir, "middleware.js")
    write_files({dest: src})
    print("📄 middleware.js créé")


def install_packages(project_dir, packages):
    print("📦 Installation des packages supplémentaires...")
    try:
        subprocess.run(["npm", "install"] + packages, cwd=project_dir, check=True)
        print(f"✅ Packages installés : {', '.join(packages)}")
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'installation des packages : {e}")



def main():
    project_name = input("Nom du projet Next.js ? (default: test) ") or "test"
    use_i18n = input("Utiliser i18n (multi-language) ? (y/n) ") or "n"
    add_example_page = input("Ajouter une page d'exemple pour démarrer ? (y/n) ") or "y"

    subprocess.run(["npx", "create-next-app@latest", project_name], check=True)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(project_name)
    app_dir = os.path.join(root_dir, "app")
    public_dir = os.path.join(root_dir, "public")
    file_content_dir = os.path.join(script_dir, "files_content")
    files_content_i18n_dir = os.path.join(file_content_dir, "i18n")

    clean_app_and_public(app_dir, public_dir)
    setup_root_folders(root_dir)

    locale_dir, languages, default_locale = None, [], "fr"
    if use_i18n.lower() == "y":
        locale_dir, languages, default_locale = setup_i18n(app_dir, root_dir, files_content_i18n_dir)

    styles_dir = setup_styles(root_dir, app_dir)
    setup_components(app_dir)

    main_dir = locale_dir if use_i18n.lower() == "y" else app_dir
    files_to_clear = [
        os.path.join(styles_dir, "page", "page.module.css"),
        os.path.join(main_dir, "globals.css"),
        
    ]

    clear_files(files_to_clear)

    file_mapping = {}

    layout_file = "layout_i18n.txt" if use_i18n.lower() == "y" else "layout.txt"
    file_mapping = {
        os.path.join(main_dir, "layout.js"): os.path.join(file_content_dir, "layout", layout_file)
    }

    if add_example_page.lower() == "y":
        file_mapping.update({
            os.path.join(main_dir, "page.js"): os.path.join(file_content_dir, "page", "page_example.txt"),
            os.path.join(styles_dir, "page", "page.module.css"): os.path.join(file_content_dir, "css", "page_css_example.txt"),
            os.path.join(main_dir, "globals.css"): os.path.join(file_content_dir, "global", "global_example.txt"),
        })
    else:
        file_mapping.update({
            os.path.join(main_dir, "page.js"): os.path.join(file_content_dir, "page", "page.txt"),
            os.path.join(main_dir, "globals.css"): os.path.join(file_content_dir, "global", "global.txt"),
            os.path.join(styles_dir, "page", "page.module.css"): os.path.join(file_content_dir, "css", "page_css.txt"),
        })

    write_files(file_mapping)

    if use_i18n.lower() == "y":
        setup_next_config(root_dir, file_content_dir)
        setup_middleware(root_dir, files_content_i18n_dir)

    add_favicon(public_dir, file_content_dir)

    extra_packages = [
        "next-intl",
        "resend",
        "@react-email/render",
        "@vercel/analytics",
        "@vercel/speed-insights",
        "framer-motion"
    ]
    install_packages(root_dir, extra_packages)

    print(f"\n{GREEN}✅ Projet Next.js prêt dans {root_dir}{RESET}")


if __name__ == "__main__":
    main()
