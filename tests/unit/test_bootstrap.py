from scripts.bootstrap import freeze_constraints, parse_node_version, python_install_command, supports_node


def test_default_install_uses_constraints() -> None:
    command = python_install_command(update=False)
    assert "--constraint" in command
    assert "--upgrade" not in command


def test_update_install_upgrades_without_constraints() -> None:
    command = python_install_command(update=True)
    assert "--upgrade" in command
    assert "--constraint" not in command


def test_freeze_constraints_excludes_editable_and_tooling() -> None:
    output = "setuptools==80.0\n-e git+https://example.invalid/repo.git#egg=teluguvoice_x\npytest==9.2.0\n"
    assert freeze_constraints(output, "26.3.1") == "pip==26.3.1\npytest==9.2.0\n"


def test_node_version_support() -> None:
    assert supports_node(parse_node_version("v22.24.0"))
    assert supports_node(parse_node_version("v24.15.0"))
    assert not supports_node(parse_node_version("v22.12.0"))
    assert not supports_node(parse_node_version("v20.19.0"))
