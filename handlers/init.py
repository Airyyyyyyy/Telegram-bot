from .auth_handlers import register_auth_handlers
from .bill_handlers import register_bill_handlers
from .data_handlers import register_data_handlers
from .menu_handlers import register_menu_handlers
from .profile_handlers import register_profile_handlers
# from .registration_handlers import register_registration_handlers
from .conversation_handlers import get_conversation_handlers

def register_handlers(application):
    register_auth_handlers(application)
    register_bill_handlers(application)
    register_data_handlers(application)
    register_menu_handlers(application)
    register_profile_handlers(application)
    # register_registration_handlers(application)
    
    # Add conversation handlers
    # for handler in get_conversation_handlers():
    #     application.add_handler(handler)