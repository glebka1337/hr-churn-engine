class ServiceError(Exception):
    """Base class for all service-related errors."""
    pass

class InfrastructureError(ServiceError):
    """Raised when an infrastructure component (DB, Cache) fails."""
    pass

class ResourceNotFoundError(ServiceError):
    """Raised when a requested resource is not found."""
    pass
