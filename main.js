#!/usr/bin/env node

import fs from "fs";
import path from "path";
import { execSync } from "child_process";
import inquirer from "inquirer";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// === Utils (log colors) ===
const log = {
  green: (msg) => console.log(`\x1b[32m${msg}\x1b[0m`),
  red: (msg) => console.log(`\x1b[31m${msg}\x1b[0m`),
  yellow: (msg) => console.log(`\x1b[33m${msg}\x1b[0m`),
  grey: (msg) => console.log(`\x1b[90m${msg}\x1b[0m`),
};

// === Functions ===

function runNextjsProject(projectName) {
  execSync(`npx create-next-app@latest ${projectName}`, { stdio: "inherit" });
  return path.join(process.cwd(), projectName);
}

function cleanAppAndPublic(appDir, publicDir) {
  const favicon = path.join(appDir, "favicon.ico");
  if (fs.existsSync(favicon)) {
    fs.rmSync(favicon);
    console.log("🗑️ favicon.ico supprimé");
  }

  const pageCss = path.join(appDir, "page.module.css");
  if (fs.existsSync(pageCss)) {
    fs.rmSync(pageCss);
    console.log("🗑️ page.module.css supprimé dans app/");
  }

  const toRemove = [
    "file.svg",
    "globe.svg",
    "next.svg",
    "vercel.svg",
    "window.svg",
  ];
  toRemove.forEach((f) => {
    const fPath = path.join(publicDir, f);
    if (fs.existsSync(fPath)) {
      fs.rmSync(fPath);
      console.log(`🗑️ ${f} supprimé de public/`);
    }
  });

  ["icons", "images", "logo"].forEach((d) => {
    fs.mkdirSync(path.join(publicDir, d), { recursive: true });
    console.log(`📁 Dossier public/${d} créé`);
  });
}

function clearFiles(files) {
  files.forEach((filePath) => {
    if (fs.existsSync(filePath)) {
      fs.writeFileSync(filePath, "");
      console.log(`🗑️ Contenu de ${filePath} supprimé`);
    }
  });
}

function writeFiles(fileMapping) {
  for (const [dest, src] of Object.entries(fileMapping)) {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    const content = fs.readFileSync(src, "utf-8");
    fs.writeFileSync(dest, content, "utf-8");
    console.log(`✨ ${src} écrit dans ${dest}`);
  }
}

function addFavicon(publicDir, fileContentDir) {
  const faviconSrc = path.join(fileContentDir, "favicon.ico");
  const faviconDest = path.join(publicDir, "favicon.ico");

  if (fs.existsSync(faviconSrc)) {
    fs.copyFileSync(faviconSrc, faviconDest);
    console.log(`✨ favicon.ico ajouté dans ${faviconDest}`);
  } else {
    console.log("⚠️ favicon.ico introuvable dans file_content_dir");
  }
}

function installPackages(projectDir, packages) {
  console.log("📦 Installation des packages supplémentaires...");
  try {
    execSync(`npm install ${packages.join(" ")}`, {
      cwd: projectDir,
      stdio: "inherit",
    });
    console.log(`✅ Packages installés : ${packages.join(", ")}`);
  } catch (err) {
    console.log("❌ Erreur lors de l'installation des packages :", err.message);
  }
}

function setupI18n(appDir, rootDir, filesContentI18nDir) {
  const localeDir = path.join(appDir, "[locale]");
  fs.mkdirSync(localeDir, { recursive: true });
  console.log("🌍 Dossier app/[locale] créé");

  // Déplacer fichiers
  ["page.js", "layout.js", "globals.css"].forEach((f) => {
    const oldPath = path.join(appDir, f);
    if (fs.existsSync(oldPath)) {
      fs.renameSync(oldPath, path.join(localeDir, f));
      console.log(`📦 ${f} déplacé dans app/[locale]/`);
    }
  });

  return inquirer
    .prompt([
      {
        type: "input",
        name: "langs",
        message: "🌐 Entrez les langues (ex: fr,en,it)",
        default: "fr,en",
      },
      {
        type: "input",
        name: "defaultLang",
        message: "Langue par défaut ?",
        default: "fr",
      },
    ])
    .then(({ langs, defaultLang }) => {
      const languages = langs.split(",").map((l) => l.trim());
      const defaultLocale = languages.includes(defaultLang)
        ? defaultLang
        : languages[0];

      // Messages/
      const messagesDir = path.join(rootDir, "messages");
      fs.mkdirSync(messagesDir, { recursive: true });
      languages.forEach((lang) => {
        fs.writeFileSync(path.join(messagesDir, `${lang}.json`), "{}");
        console.log(`📄 messages/${lang}.json créé`);
      });

      // i18n/
      const i18nDir = path.join(rootDir, "i18n");
      fs.mkdirSync(i18nDir, { recursive: true });

      const navigationContent = fs.readFileSync(
        path.join(filesContentI18nDir, "navigation.txt"),
        "utf-8"
      );
      const requestContent = fs.readFileSync(
        path.join(filesContentI18nDir, "request.txt"),
        "utf-8"
      );

      const localesArray = languages.map((l) => `"${l}"`).join(", ");
      const routingContent = `import { defineRouting } from "next-intl/routing";

export const routing = defineRouting({
  locales: [${localesArray}],
  defaultLocale: "${defaultLocale}",
});`;

      const files = {
        "navigation.js": navigationContent,
        "routing.js": routingContent,
        "request.js": requestContent,
      };

      for (const [fname, content] of Object.entries(files)) {
        fs.writeFileSync(path.join(i18nDir, fname), content, "utf-8");
        console.log(`📄 i18n/${fname} créé`);
      }

      return { localeDir, languages, defaultLocale };
    });
}

// === MAIN ===
async function main() {
  const answers = await inquirer.prompt([
    {
      type: "input",
      name: "projectName",
      message: "Nom du projet Next.js ?",
      default: "test",
    },
    {
      type: "confirm",
      name: "useI18n",
      message: "Utiliser i18n (multi-language) ?",
      default: false,
    },
    {
      type: "confirm",
      name: "addExamplePage",
      message: "Ajouter une page d'exemple pour démarrer ?",
      default: true,
    },
  ]);

  const { projectName, useI18n, addExamplePage } = answers;

  // Créer projet
  runNextjsProject(projectName);

  const rootDir = path.resolve(projectName);
  const appDir = path.join(rootDir, "app");
  const publicDir = path.join(rootDir, "public");
  const fileContentDir = path.join(__dirname, "files_content");
  const filesContentI18nDir = path.join(fileContentDir, "i18n");

  cleanAppAndPublic(appDir, publicDir);

  // Créer API et DATA
  fs.mkdirSync(path.join(rootDir, "api"), { recursive: true });
  fs.mkdirSync(path.join(rootDir, "data", "products"), { recursive: true });
  console.log("📁 Dossiers api/ et data/products créés");

  // Styles
  const stylesDir = path.join(rootDir, "styles");
  ["header", "footer", "content", "page"].forEach((sub) =>
    fs.mkdirSync(path.join(stylesDir, sub), { recursive: true })
  );

  // Components
  const compDir = path.join(appDir, "components");
  ["header", "footer", "content", "mail"].forEach((sub) =>
    fs.mkdirSync(path.join(compDir, sub), { recursive: true })
  );
  console.log("📁 components/ avec sous-dossiers créé");

  let mainDir = appDir;
  let localeDir = null;

  if (useI18n) {
    const i18nSetup = await setupI18n(appDir, rootDir, filesContentI18nDir);
    localeDir = i18nSetup.localeDir;
    mainDir = localeDir;
  }

  // Fichiers à vider
  clearFiles([
    path.join(stylesDir, "page", "page.module.css"),
    path.join(mainDir, "globals.css"),
  ]);

  // Mapping fichiers
  let fileMapping = {};
  const layoutFile = useI18n ? "layout_i18n.txt" : "layout.txt";
  fileMapping[path.join(mainDir, "layout.js")] = path.join(
    fileContentDir,
    "layout",
    layoutFile
  );

  if (addExamplePage) {
    fileMapping = {
      ...fileMapping,
      [path.join(mainDir, "page.js")]: path.join(
        fileContentDir,
        "page",
        "page_example.txt"
      ),
      [path.join(stylesDir, "page", "page.module.css")]: path.join(
        fileContentDir,
        "css",
        "page_css_example.txt"
      ),
      [path.join(mainDir, "globals.css")]: path.join(
        fileContentDir,
        "global",
        "global_example.txt"
      ),
    };
  } else {
    fileMapping = {
      ...fileMapping,
      [path.join(mainDir, "page.js")]: path.join(
        fileContentDir,
        "page",
        "page.txt"
      ),
      [path.join(stylesDir, "page", "page.module.css")]: path.join(
        fileContentDir,
        "css",
        "page_css.txt"
      ),
      [path.join(mainDir, "globals.css")]: path.join(
        fileContentDir,
        "global",
        "global.txt"
      ),
    };
  }

  writeFiles(fileMapping);

  addFavicon(publicDir, fileContentDir);

  installPackages(rootDir, [
    "next-intl",
    "resend",
    "@react-email/render",
    "@vercel/analytics",
    "@vercel/speed-insights",
  ]);

  log.green(`\n✅ Projet Next.js prêt dans ${rootDir}`);
}

main();
