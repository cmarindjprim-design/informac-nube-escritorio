"""Nombre de la carpeta en el menú lateral del Explorador: "Nube <EMPRESA>".

Uso: python branding/nombre_empresa.py <carpeta-del-codigo-nextcloud-desktop>

Cómo funciona:
- El panel de la nube (app informacnube) informa en las "capacidades" del servidor la empresa
  del usuario conectado: {"informacnube": {"empresa": "AJGEOTECH"}}.
- El programa guarda ese nombre en su configuración (por cuenta), para tenerlo también al
  arrancar sin conexión, y lo usa en el menú lateral: "Nube AJGEOTECH".
- Si el usuario no tiene empresa, el menú lateral dice "Nube de trabajo".
- Con dos cuentas en el mismo PC se agrega el nombre de la persona: "Nube AJGEOTECH - Abelardo Julio".
- El nombre del programa (bandeja, ventanas, instalador) sigue siendo "Informac Nube".
"""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]).resolve()


def patch(rel: str, old: str, new: str) -> None:
    f = SRC / rel
    text = f.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise SystemExit(f"nombre_empresa: no encontré exactamente una vez el punto a cambiar en {rel}")
    f.write_text(text.replace(old, new), encoding="utf-8")
    print("nombre_empresa: parchado", rel)


# 1) Capacidades: leer la empresa que informa el panel.
patch("src/libsync/capabilities.h",
      "    [[nodiscard]] bool serverHasValidSubscription() const;\n",
      "    [[nodiscard]] bool serverHasValidSubscription() const;\n"
      "    [[nodiscard]] QString informacEmpresa() const;\n")
patch("src/libsync/capabilities.cpp",
      "bool Capabilities::serverHasValidSubscription() const\n",
      "QString Capabilities::informacEmpresa() const\n"
      "{\n"
      "    return _capabilities[QStringLiteral(\"informacnube\")].toMap().value(QStringLiteral(\"empresa\")).toString().trimmed();\n"
      "}\n\n"
      "bool Capabilities::serverHasValidSubscription() const\n")

# 2) Folder: nombre del menú lateral y actualización cuando cambia la empresa.
patch("src/gui/folder.cpp",
      "QString Folder::sidebarDisplayName() const\n{\n",
      "static QString informacEmpresaDeCuenta(const OCC::AccountPtr &account)\n"
      "{\n"
      "    if (!account) {\n"
      "        return {};\n"
      "    }\n"
      "    const auto actual = account->capabilities().informacEmpresa();\n"
      "    if (!actual.isEmpty()) {\n"
      "        return actual;\n"
      "    }\n"
      "    QSettings s(OCC::ConfigFile().configFile(), QSettings::IniFormat);\n"
      "    return s.value(QStringLiteral(\"InformacEmpresa/\") + account->id()).toString().trimmed();\n"
      "}\n\n"
      "QString Folder::sidebarDisplayName() const\n{\n"
      "    if (remotePath().isEmpty() || remotePath() == QLatin1String(\"/\")) {\n"
      "        const auto empresa = informacEmpresaDeCuenta(accountState()->account());\n"
      "        auto nombre = empresa.isEmpty() ? QStringLiteral(\"Nube de trabajo\") : QStringLiteral(\"Nube %1\").arg(empresa);\n"
      "        if (AccountManager::instance()->accounts().size() > 1) {\n"
      "            nombre = QStringLiteral(\"%1 - %2\").arg(nombre, accountState()->account()->prettyName());\n"
      "        }\n"
      "        return nombre;\n"
      "    }\n")

patch("src/gui/folder.cpp",
      "    connect(_accountState.data(), &AccountState::isConnectedChanged, this, &Folder::canSyncChanged);\n",
      "    connect(_accountState.data(), &AccountState::isConnectedChanged, this, &Folder::canSyncChanged);\n"
      "    connect(_accountState->account().data(), &Account::capabilitiesChanged, this, [this]() {\n"
      "        const auto account = _accountState->account();\n"
      "        const auto empresa = account->capabilities().informacEmpresa();\n"
      "        QSettings s(ConfigFile().configFile(), QSettings::IniFormat);\n"
      "        const auto clave = QStringLiteral(\"InformacEmpresa/\") + account->id();\n"
      "        if (s.value(clave).toString() != empresa) {\n"
      "            if (empresa.isEmpty()) {\n"
      "                s.remove(clave);\n"
      "            } else {\n"
      "                s.setValue(clave, empresa);\n"
      "            }\n"
      "            s.sync();\n"
      "            FolderMan::instance()->navigationPaneHelper().scheduleUpdateCloudStorageRegistry();\n"
      "        }\n"
      "    });\n")

print("nombre_empresa: listo")
