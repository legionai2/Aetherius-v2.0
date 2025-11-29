"""
Enterprise SaaS Module with Multi-Tenancy and Billing.
Supports pricing tiers, shared workspaces, and priority support.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class PricingTier(Enum):
    """Pricing tier levels."""
    FREE = "free"
    STARTER = "starter"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"


@dataclass
class Tenant:
    """Represents an organization/tenant."""
    tenant_id: str
    name: str
    tier: PricingTier
    created_at: datetime = field(default_factory=datetime.now)
    users: List[str] = field(default_factory=list)
    workspaces: List[str] = field(default_factory=list)


class SaaSManager:
    """
    Enterprise SaaS management with multi-tenancy.
    Handles billing, workspaces, and feature access.
    """
    
    TIER_LIMITS = {
        PricingTier.FREE: {"users": 1, "workspaces": 1, "api_calls": 100},
        PricingTier.STARTER: {"users": 5, "workspaces": 3, "api_calls": 1000},
        PricingTier.PROFESSIONAL: {"users": 25, "workspaces": 10, "api_calls": 10000},
        PricingTier.ENTERPRISE: {"users": -1, "workspaces": -1, "api_calls": -1},
    }
    
    TIER_PRICING = {
        PricingTier.FREE: 0,
        PricingTier.STARTER: 29,
        PricingTier.PROFESSIONAL: 99,
        PricingTier.ENTERPRISE: 499,
    }
    
    def __init__(self):
        self.tenants: Dict[str, Tenant] = {}
        self.usage: Dict[str, Dict[str, int]] = {}
    
    def create_tenant(self, tenant_id: str, name: str, 
                     tier: PricingTier = PricingTier.FREE) -> Tenant:
        """Create a new tenant organization."""
        tenant = Tenant(tenant_id=tenant_id, name=name, tier=tier)
        self.tenants[tenant_id] = tenant
        self.usage[tenant_id] = {"api_calls": 0, "storage_mb": 0}
        return tenant
    
    def upgrade_tier(self, tenant_id: str, new_tier: PricingTier) -> bool:
        """Upgrade tenant to new pricing tier."""
        if tenant_id in self.tenants:
            self.tenants[tenant_id].tier = new_tier
            return True
        return False
    
    def check_limit(self, tenant_id: str, resource: str) -> Dict[str, Any]:
        """Check if tenant is within resource limits."""
        tenant = self.tenants.get(tenant_id)
        if not tenant:
            return {"allowed": False, "error": "Tenant not found"}
        
        limits = self.TIER_LIMITS[tenant.tier]
        limit = limits.get(resource, 0)
        
        if limit == -1:  # Unlimited
            return {"allowed": True, "limit": "unlimited"}
        
        current = self.usage.get(tenant_id, {}).get(resource, 0)
        return {
            "allowed": current < limit,
            "current": current,
            "limit": limit,
            "remaining": max(0, limit - current)
        }
    
    def record_usage(self, tenant_id: str, resource: str, amount: int = 1) -> bool:
        """Record resource usage for billing."""
        if tenant_id not in self.usage:
            return False
        
        check = self.check_limit(tenant_id, resource)
        if not check["allowed"]:
            return False
        
        self.usage[tenant_id][resource] = self.usage[tenant_id].get(resource, 0) + amount
        return True
    
    def get_billing_summary(self, tenant_id: str) -> Dict[str, Any]:
        """Get billing summary for tenant."""
        tenant = self.tenants.get(tenant_id)
        if not tenant:
            return {"error": "Tenant not found"}
        
        return {
            "tenant": tenant.name,
            "tier": tenant.tier.value,
            "monthly_cost": self.TIER_PRICING[tenant.tier],
            "usage": self.usage.get(tenant_id, {}),
            "limits": self.TIER_LIMITS[tenant.tier]
        }
    
    def create_workspace(self, tenant_id: str, workspace_name: str) -> Optional[str]:
        """Create a shared workspace for tenant."""
        tenant = self.tenants.get(tenant_id)
        if not tenant:
            return None
        
        check = self.check_limit(tenant_id, "workspaces")
        if not check["allowed"]:
            return None
        
        workspace_id = f"ws_{tenant_id}_{len(tenant.workspaces)}"
        tenant.workspaces.append(workspace_id)
        return workspace_id
