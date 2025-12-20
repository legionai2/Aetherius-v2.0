"""
Tests for Multi-Language IDE Features.
Tests DyadBridge language detection, code generation, and IDEChain style support.
"""

import pytest

from jarvis.ide.dyad_bridge import (
    CodingStyle,
    DyadBridge,
    DyadResult,
    RuntimeInfo,
    SupportedLanguage,
)
from jarvis.ide.ide_chain import ChainStage, CodeGenResult, IDEChain, RiskDecision


class TestSupportedLanguageEnum:
    """Test SupportedLanguage enum values."""

    def test_python_value(self):
        assert SupportedLanguage.PYTHON.value == "python"

    def test_javascript_value(self):
        assert SupportedLanguage.JAVASCRIPT.value == "javascript"

    def test_java_value(self):
        assert SupportedLanguage.JAVA.value == "java"

    def test_typescript_value(self):
        assert SupportedLanguage.TYPESCRIPT.value == "typescript"

    def test_all_languages_exist(self):
        langs = [l.value for l in SupportedLanguage]
        assert "python" in langs
        assert "javascript" in langs
        assert "java" in langs
        assert "typescript" in langs


class TestCodingStyleEnum:
    """Test CodingStyle enum values."""

    def test_functional_value(self):
        assert CodingStyle.FUNCTIONAL.value == "functional"

    def test_imperative_value(self):
        assert CodingStyle.IMPERATIVE.value == "imperative"

    def test_mixed_value(self):
        assert CodingStyle.MIXED.value == "mixed"


class TestDyadBridgeLanguageDetection:
    """Test DyadBridge.detect_language method."""

    @pytest.fixture
    def bridge(self):
        return DyadBridge()

    def test_detect_python_explicit(self, bridge):
        result = bridge.detect_language("write a python script")
        assert result == SupportedLanguage.PYTHON

    def test_detect_python_flask(self, bridge):
        result = bridge.detect_language("create a flask web app")
        assert result == SupportedLanguage.PYTHON

    def test_detect_javascript_explicit(self, bridge):
        result = bridge.detect_language("write javascript code")
        assert result == SupportedLanguage.JAVASCRIPT

    def test_detect_javascript_node(self, bridge):
        result = bridge.detect_language("create a nodejs server")
        assert result == SupportedLanguage.JAVASCRIPT

    def test_detect_javascript_react(self, bridge):
        result = bridge.detect_language("build a react component")
        assert result == SupportedLanguage.JAVASCRIPT

    def test_detect_java_explicit(self, bridge):
        result = bridge.detect_language("write java code")
        assert result == SupportedLanguage.JAVA

    def test_detect_java_spring(self, bridge):
        result = bridge.detect_language("create a spring boot app")
        assert result == SupportedLanguage.JAVA

    def test_detect_typescript_explicit(self, bridge):
        result = bridge.detect_language("write typescript code")
        assert result == SupportedLanguage.TYPESCRIPT

    def test_default_to_python(self, bridge):
        result = bridge.detect_language("create a calculator")
        assert result == SupportedLanguage.PYTHON


class TestDyadBridgeStyleDetection:
    """Test DyadBridge.detect_coding_style method."""

    @pytest.fixture
    def bridge(self):
        return DyadBridge()

    def test_detect_functional_explicit(self, bridge):
        result = bridge.detect_coding_style("use functional programming")
        assert result == CodingStyle.FUNCTIONAL

    def test_detect_functional_lambda(self, bridge):
        result = bridge.detect_coding_style("use lambda functions and map filter")
        assert result == CodingStyle.FUNCTIONAL

    def test_detect_functional_immutable(self, bridge):
        result = bridge.detect_coding_style("use immutable data structures")
        assert result == CodingStyle.FUNCTIONAL

    def test_detect_imperative_explicit(self, bridge):
        result = bridge.detect_coding_style("use imperative style")
        assert result == CodingStyle.IMPERATIVE

    def test_detect_imperative_loop(self, bridge):
        result = bridge.detect_coding_style("use loop based iteration")
        assert result == CodingStyle.IMPERATIVE

    def test_detect_imperative_class(self, bridge):
        result = bridge.detect_coding_style("create a class with methods")
        assert result == CodingStyle.IMPERATIVE

    def test_default_to_mixed(self, bridge):
        result = bridge.detect_coding_style("create a calculator")
        assert result == CodingStyle.MIXED


class TestDyadBridgeGenerate:
    """Test DyadBridge.generate with language/style parameters."""

    @pytest.fixture
    def bridge(self):
        return DyadBridge()

    def test_generate_javascript_functional(self, bridge):
        result = bridge.generate("hello world", language="javascript", style="functional")
        assert result.success is True
        assert result.language == "javascript"
        assert result.coding_style == "functional"
        assert result.code

    def test_generate_java_imperative(self, bridge):
        result = bridge.generate("hello world", language="java", style="imperative")
        assert result.success is True
        assert result.language == "java"
        assert result.coding_style == "imperative"
        assert "class" in result.code.lower() or "public" in result.code.lower()

    def test_generate_python_default(self, bridge):
        result = bridge.generate("python calculator")
        assert result.success is True
        assert result.language == "python"

    def test_generate_with_enum_language(self, bridge):
        result = bridge.generate("hello", language=SupportedLanguage.JAVASCRIPT)
        assert result.success is True
        assert result.language == "javascript"

    def test_generate_with_enum_style(self, bridge):
        result = bridge.generate("hello", style=CodingStyle.FUNCTIONAL)
        assert result.success is True
        assert result.coding_style == "functional"

    def test_generate_auto_detect_language(self, bridge):
        result = bridge.generate("create a nodejs express server")
        assert result.success is True
        assert result.language == "javascript"

    def test_generate_auto_detect_style(self, bridge):
        result = bridge.generate("use functional programming with map and filter")
        assert result.success is True
        assert result.coding_style == "functional"


class TestDyadBridgeRuntimeCheck:
    """Test DyadBridge.check_runtime method."""

    @pytest.fixture
    def bridge(self):
        return DyadBridge()

    def test_check_python_runtime(self, bridge):
        info = bridge.check_runtime(SupportedLanguage.PYTHON)
        assert isinstance(info, RuntimeInfo)
        assert info.language == SupportedLanguage.PYTHON
        assert info.available is True

    def test_check_javascript_runtime(self, bridge):
        info = bridge.check_runtime(SupportedLanguage.JAVASCRIPT)
        assert isinstance(info, RuntimeInfo)
        assert info.language == SupportedLanguage.JAVASCRIPT

    def test_check_java_runtime(self, bridge):
        info = bridge.check_runtime(SupportedLanguage.JAVA)
        assert isinstance(info, RuntimeInfo)
        assert info.language == SupportedLanguage.JAVA

    def test_runtime_caching(self, bridge):
        info1 = bridge.check_runtime(SupportedLanguage.PYTHON)
        info2 = bridge.check_runtime(SupportedLanguage.PYTHON)
        assert info1 is info2


class TestIDEChainGenerate:
    """Test IDEChain.generate with language/style parameters."""

    @pytest.fixture
    def chain(self):
        return IDEChain(dev_mode=False)

    def test_generate_with_language(self, chain):
        result = chain.generate("hello world", language="javascript")
        assert result.success is True
        assert result.language == "javascript"

    def test_generate_with_style(self, chain):
        result = chain.generate("hello world", style="functional")
        assert result.success is True
        assert result.coding_style == "functional"

    def test_generate_with_both_params(self, chain):
        result = chain.generate("hello", language="java", style="imperative")
        assert result.success is True
        assert result.language == "java"
        assert result.coding_style == "imperative"

    def test_generate_with_enums(self, chain):
        result = chain.generate(
            "hello",
            language=SupportedLanguage.TYPESCRIPT,
            style=CodingStyle.MIXED,
        )
        assert result.success is True

    def test_ooda_trace_includes_language(self, chain):
        result = chain.generate("hello", language="javascript")
        observe_stage = result.ooda_trace[0]
        assert "requested_language" in observe_stage
        assert observe_stage["requested_language"] == "javascript"

    def test_ooda_trace_includes_style(self, chain):
        result = chain.generate("hello", style="functional")
        observe_stage = result.ooda_trace[0]
        assert "requested_style" in observe_stage
        assert observe_stage["requested_style"] == "functional"

    def test_ooda_decide_includes_language(self, chain):
        result = chain.generate("hello", language="java")
        decide_stages = [t for t in result.ooda_trace if t.get("stage") == "decide"]
        assert len(decide_stages) > 0
        assert "target_language" in decide_stages[0]

    def test_ooda_decide_includes_style(self, chain):
        result = chain.generate("hello", style="imperative")
        decide_stages = [t for t in result.ooda_trace if t.get("stage") == "decide"]
        assert len(decide_stages) > 0
        assert "target_style" in decide_stages[0]


class TestIDEChainGenerateFullProject:
    """Test IDEChain.generate_full_project with language/style params."""

    @pytest.fixture
    def chain(self):
        return IDEChain(dev_mode=False)

    def test_full_project_with_language(self, chain):
        result = chain.generate_full_project("hello app", language="javascript")
        assert result.success is True
        assert result.language == "javascript"

    def test_full_project_with_style(self, chain):
        result = chain.generate_full_project("hello app", style="functional")
        assert result.success is True
        assert result.coding_style == "functional"


class TestCodeGenResultDataclass:
    """Test CodeGenResult dataclass with coding_style field."""

    def test_default_coding_style(self):
        result = CodeGenResult(success=True)
        assert result.coding_style == "imperative"

    def test_custom_coding_style(self):
        result = CodeGenResult(success=True, coding_style="functional")
        assert result.coding_style == "functional"

    def test_all_fields_present(self):
        result = CodeGenResult(
            success=True,
            code="print('hello')",
            language="python",
            coding_style="functional",
            files={"main.py": "print('hello')"},
        )
        assert result.success is True
        assert result.language == "python"
        assert result.coding_style == "functional"


class TestDyadResultDataclass:
    """Test DyadResult dataclass with coding_style field."""

    def test_default_coding_style(self):
        result = DyadResult(success=True)
        assert result.coding_style == "imperative"

    def test_custom_coding_style(self):
        result = DyadResult(success=True, coding_style="functional")
        assert result.coding_style == "functional"


class TestJavaScriptCodeGeneration:
    """Test JavaScript code generation templates."""

    @pytest.fixture
    def bridge(self):
        return DyadBridge()

    def test_js_functional_has_const(self, bridge):
        result = bridge.generate("hello world", language="javascript", style="functional")
        assert "const" in result.code

    def test_js_imperative_has_function(self, bridge):
        result = bridge.generate("hello world", language="javascript", style="imperative")
        assert "function" in result.code

    def test_js_generates_package_json(self, bridge):
        result = bridge.generate("node app", language="javascript")
        assert "package.json" in result.files


class TestJavaCodeGeneration:
    """Test Java code generation templates."""

    @pytest.fixture
    def bridge(self):
        return DyadBridge()

    def test_java_has_class(self, bridge):
        result = bridge.generate("hello world", language="java")
        assert "class" in result.code or "public" in result.code

    def test_java_has_main_method(self, bridge):
        result = bridge.generate("hello app", language="java")
        assert "main" in result.code.lower() or "Main" in result.code

    def test_java_generates_readme(self, bridge):
        result = bridge.generate("java app", language="java")
        assert "README.md" in result.files or len(result.files) > 0
