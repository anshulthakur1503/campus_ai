"""
Django signals for Users app.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
import logging

from .models import CustomUser

logger = logging.getLogger(__name__)


@receiver(post_save, sender=CustomUser)
def user_created_signal(sender, instance, created, **kwargs):
    """
    Signal handler for new user creation.
    Sends welcome email to newly created users.
    
    Args:
        sender: The model sending the signal
        instance: The user instance
        created: Boolean indicating if the user was created
        **kwargs: Additional keyword arguments
    """
    if created:
        logger.info(f"New user created: {instance.email} ({instance.role})")
        
        # Send welcome email
        try:
            subject = f"Welcome to Smart Campus Management System - {instance.get_role_display()}"
            message = f"""
            Dear {instance.get_full_name()},
            
            Welcome to the Smart Campus Management System!
            
            Your account has been successfully created as a {instance.get_role_display()}.
            
            Login Details:
            Email: {instance.email}
            
            Please visit the system and update your password for security.
            
            Best Regards,
            Campus System Administration Team
            """
            
            if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
                logger.info(f"Welcome email (console mode): {instance.email}")
            else:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [instance.email],
                    fail_silently=False,
                )
                logger.info(f"Welcome email sent to: {instance.email}")
        except Exception as e:
            logger.error(f"Failed to send welcome email: {str(e)}")
