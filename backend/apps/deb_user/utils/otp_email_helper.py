from django.conf import settings


def prepare_otp_email(email: str, otp: str, template_context: dict = None) -> dict:
    """
    Prepares the OTP email content.

    Args:
        email (str): Recipient email.
        otp (str): OTP code.
        template_context (dict, optional): Additional context for template. Defaults to None.

    Returns:
        dict: Dictionary containing email parameters for sending.
    """
    if template_context is None:
        template_context = {}

    subject = template_context.get('subject', "Your OTP for Cnext Signup/Login")
    from_email = template_context.get('from_email', settings.SERVER_EMAIL)
    to = [email]

    otp_expiry_minutes = template_context.get('otp_expiry_minutes', 10)

    text_content = template_context.get(
        'text_content',
        f"Your OTP is: {otp}\n\n"
        f"This OTP will expire in {otp_expiry_minutes} minutes.\n"
        f"Please do not disclose this OTP to anyone."
    )

    html_content = template_context.get(
        'html_content',
        f"""
        <p>Hello,</p>
        <p>Your OTP for authentication is <strong>{otp}</strong></p>
        <p>This OTP will expire in {otp_expiry_minutes} minutes.</p>
        <p><strong>Please do not disclose this OTP to anyone.</strong></p>
        """
    )

    return {
        "subject": subject,
        "from_email": from_email,
        "to": to,
        "text_content": text_content,
        "html_content": html_content,

       
        "otp": True
    }
