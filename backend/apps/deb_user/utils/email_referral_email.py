from django.conf import settings
from django.template import Template, Context


def prepare_deb_referral_email(
    email: str,
    template_context: dict = None,
) -> dict:
    """
    Prepares The Daily Education Brief referral email content.

    Args:
        email (str): Recipient email.
        template_context (dict, optional): Additional context for template overrides.

    Returns:
        dict: Dictionary containing email parameters for sending.
    """
    if template_context is None:
        template_context = {}

    referrer_name = template_context.get("referrer_name", "Someone you know")

    subject = template_context.get(
        "subject",
        "You’ve been invited to The Daily Education Brief",
    )

    from_email = template_context.get(
        "from_email",
        settings.SERVER_EMAIL,
    )

    to = [email]

    text_content = template_context.get(
        "text_content",
        (
            f"{referrer_name} thought you might find The Daily Education Brief useful.\n\n"
            "A curated daily update for educationists covering policy, research, "
            "expert opinions, and relevant opportunities.\n\n"
            "Explore and subscribe to stay informed."
        ),
    )

    default_html_template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Welcome</title>
  <style>
    body { margin:0; padding:0; background-color:#f2f2f8; font-family:Arial, Helvetica, sans-serif; }
    img { display:block; border:0; line-height:0; }
    .explore-now { padding-right: 10px; padding-bottom: 0px; }

    @media screen and (max-width:480px){
      .container { width:100% !important; padding:15px !important; }
      .stack-buttons { display:block !important; width:100% !important; }
      .stack-buttons td { display:block !important; width:100% !important; padding:0 !important; margin-bottom:10px !important; }
      .info-card { width:100% !important; display:block !important; padding:15px !important; }
      .highlight-item td { display:block !important; width:100% !important; padding-bottom:6px !important; }
      .explore-now { padding-right: 0px; padding-bottom: 10px; }
    }
  </style>
</head>
<body>

<table width="100%" cellpadding="0" cellspacing="0" border="0">
  <tr>
    <td align="center" style="padding:10px 0; background-color:#f2f2f8;">

      <table width="500" cellpadding="0" cellspacing="0" border="0"
        style="max-width:500px; width:100%; background:#ffffff; border-radius:8px; padding:20px;"
        class="container">

        <tr>
          <td align="center" style="padding-top:24px; padding-bottom:24px;">
            <img src="https://cache.careers360.mobi/media/private/deb/deb_logo.png"
              width="200" height="58" alt="Logo" />
          </td>
        </tr>

        <tr>
          <td style="font-size:16px; font-weight:bold; line-height:1.38; color:#1f2937; padding-bottom:12px;">
            Hello {{ referrer_name }},
          </td>
        </tr>

        <tr>
          <td style="font-size:14px; line-height:1.57; color:#4b5563; padding-bottom:16px;">
            {{ referrer_name }} thought you might find
            <b>The Daily Education Brief</b> useful and asked us to share this with you.
          </td>
        </tr>

      </table>

    </td>
  </tr>
</table>

</body>
</html>
"""

    html_template = Template(
        template_context.get("html_content", default_html_template)
    )

    html_content = html_template.render(
        Context(
            {
                "referrer_name": referrer_name,
            }
        )
    )

    return {
        "subject": subject,
        "from_email": from_email,
        "to": to,
        "text_content": text_content,
        "html_content": html_content,
        "is_deb_referral": True,
    }
