"""
Comprehensive tests for jarvis/classes/saas.py
Targets: PricingTier, Tenant, SaaSManager
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestSaasImport:
    """Test saas module imports."""
    
    def test_saas_import(self):
        from jarvis.classes import saas
        assert saas is not None
    
    def test_pricing_tier_import(self):
        from jarvis.classes.saas import PricingTier
        assert PricingTier is not None
    
    def test_tenant_import(self):
        from jarvis.classes.saas import Tenant
        assert Tenant is not None
    
    def test_saas_manager_import(self):
        from jarvis.classes.saas import SaaSManager
        assert SaaSManager is not None


class TestPricingTier:
    """Test PricingTier enum."""
    
    def test_free_tier(self):
        from jarvis.classes.saas import PricingTier
        assert PricingTier.FREE.value == "free"
    
    def test_starter_tier(self):
        from jarvis.classes.saas import PricingTier
        assert PricingTier.STARTER.value == "starter"
    
    def test_professional_tier(self):
        from jarvis.classes.saas import PricingTier
        assert PricingTier.PROFESSIONAL.value == "professional"
    
    def test_enterprise_tier(self):
        from jarvis.classes.saas import PricingTier
        assert PricingTier.ENTERPRISE.value == "enterprise"


class TestTenant:
    """Test Tenant dataclass."""
    
    def test_basic_tenant(self):
        from jarvis.classes.saas import Tenant, PricingTier
        tenant = Tenant(tenant_id="t1", name="Test Org", tier=PricingTier.FREE)
        assert tenant.tenant_id == "t1"
        assert tenant.name == "Test Org"
        assert tenant.tier == PricingTier.FREE
    
    def test_tenant_defaults(self):
        from jarvis.classes.saas import Tenant, PricingTier
        tenant = Tenant(tenant_id="t1", name="Test", tier=PricingTier.STARTER)
        assert tenant.users == []
        assert tenant.workspaces == []


class TestSaaSManagerInit:
    """Test SaaSManager initialization."""
    
    def test_init(self):
        from jarvis.classes.saas import SaaSManager
        sm = SaaSManager()
        assert sm.tenants == {}
        assert sm.usage == {}


class TestSaaSManagerTierLimits:
    """Test tier limits configuration."""
    
    def test_free_tier_limits(self):
        from jarvis.classes.saas import SaaSManager, PricingTier
        limits = SaaSManager.TIER_LIMITS[PricingTier.FREE]
        assert limits["users"] == 1
        assert limits["workspaces"] == 1
    
    def test_enterprise_unlimited(self):
        from jarvis.classes.saas import SaaSManager, PricingTier
        limits = SaaSManager.TIER_LIMITS[PricingTier.ENTERPRISE]
        assert limits["users"] == -1
        assert limits["workspaces"] == -1


class TestCreateTenant:
    """Test create_tenant method."""
    
    def test_create_tenant(self):
        from jarvis.classes.saas import SaaSManager, PricingTier
        sm = SaaSManager()
        tenant = sm.create_tenant("t1", "Test Org")
        assert tenant.tenant_id == "t1"
        assert tenant.name == "Test Org"
        assert "t1" in sm.tenants
    
    def test_create_tenant_with_tier(self):
        from jarvis.classes.saas import SaaSManager, PricingTier
        sm = SaaSManager()
        tenant = sm.create_tenant("t1", "Pro Org", tier=PricingTier.PROFESSIONAL)
        assert tenant.tier == PricingTier.PROFESSIONAL


class TestUpgradeTier:
    """Test upgrade_tier method."""
    
    def test_upgrade_tier(self):
        from jarvis.classes.saas import SaaSManager, PricingTier
        sm = SaaSManager()
        sm.create_tenant("t1", "Test")
        result = sm.upgrade_tier("t1", PricingTier.STARTER)
        assert result is True
        assert sm.tenants["t1"].tier == PricingTier.STARTER
    
    def test_upgrade_nonexistent_tenant(self):
        from jarvis.classes.saas import SaaSManager, PricingTier
        sm = SaaSManager()
        result = sm.upgrade_tier("nonexistent", PricingTier.STARTER)
        assert result is False


class TestCheckLimit:
    """Test check_limit method."""
    
    def test_check_limit_allowed(self):
        from jarvis.classes.saas import SaaSManager
        sm = SaaSManager()
        sm.create_tenant("t1", "Test")
        result = sm.check_limit("t1", "api_calls")
        assert result["allowed"] is True
    
    def test_check_limit_nonexistent_tenant(self):
        from jarvis.classes.saas import SaaSManager
        sm = SaaSManager()
        result = sm.check_limit("nonexistent", "api_calls")
        assert result["allowed"] is False
        assert "error" in result
    
    def test_check_limit_enterprise_unlimited(self):
        from jarvis.classes.saas import SaaSManager, PricingTier
        sm = SaaSManager()
        sm.create_tenant("t1", "Enterprise", tier=PricingTier.ENTERPRISE)
        result = sm.check_limit("t1", "users")
        assert result["allowed"] is True
        assert result["limit"] == "unlimited"


class TestRecordUsage:
    """Test record_usage method."""
    
    def test_record_usage(self):
        from jarvis.classes.saas import SaaSManager
        sm = SaaSManager()
        sm.create_tenant("t1", "Test")
        result = sm.record_usage("t1", "api_calls", 5)
        assert result is True
        assert sm.usage["t1"]["api_calls"] == 5
    
    def test_record_usage_nonexistent(self):
        from jarvis.classes.saas import SaaSManager
        sm = SaaSManager()
        result = sm.record_usage("nonexistent", "api_calls")
        assert result is False


class TestGetBillingSummary:
    """Test get_billing_summary method."""
    
    def test_get_billing_summary(self):
        from jarvis.classes.saas import SaaSManager
        sm = SaaSManager()
        sm.create_tenant("t1", "Test")
        result = sm.get_billing_summary("t1")
        assert result is not None
    
    def test_get_billing_summary_nonexistent(self):
        from jarvis.classes.saas import SaaSManager
        sm = SaaSManager()
        result = sm.get_billing_summary("nonexistent")
        assert result is None or "error" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
