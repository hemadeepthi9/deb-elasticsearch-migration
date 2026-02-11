from django.conf import settings
from django.template import Template, Context


def prepare_deb_referral_email(
    emails,
    template_context: dict = None,
) -> dict:
    """
    Prepares The Daily Education Brief referral email content
    for multiple recipients using BCC.

    Args:
        emails (list | dict): List or dict of recipient emails.
        template_context (dict, optional): Context for template overrides.

    Returns:
        dict: Email payload for mailer service.
    """

    if template_context is None:
        template_context = {}

    # Accept dict or list
    if isinstance(emails, dict):
        recipient_list = list(emails.values())
    else:
        recipient_list = list(emails)

    referrer_name = template_context.get("referrer_name", "Someone you know")

    subject = template_context.get(
        "subject",
        "You’ve been invited to The Daily Education Brief",
    )

    from_email = template_context.get(
        "from_email",
        settings.SERVER_EMAIL,
    )

    # IMPORTANT:
    # Put one safe email in TO (required by many mail providers)
    to = [from_email]

    # All actual recipients go in BCC
    bcc = recipient_list

    text_content = (
        f"{referrer_name} thought you might find The Daily Education Brief useful.\n\n"
        "A curated daily update for educationists covering policy, research, "
        "expert opinions, and relevant opportunities.\n\n"
        "Explore and subscribe to stay informed."
    )

    default_html_template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Welcome</title>
  <style>
    /* General resets */
    body { margin:0; padding:0; background-color:#f2f2f8; font-family:Arial, Helvetica, sans-serif; }
    img { display:block; border:0; line-height:0; }
    .explore-now {
        padding-right: 10px;
        padding-bottom: 0px;
    }
    
    /* Mobile Styles */
    @media screen and (max-width:480px){
      .container { width:100% !important; padding:15px !important; }
      .stack-buttons { display:block !important; width:100% !important; }
  .stack-buttons td { display:block !important; width:100% !important; padding:0 !important; margin-bottom:10px !important; }
      .info-card { width:100% !important; display:block !important; padding:15px !important; }
      .highlight-item td { display:block !important; width:100% !important; padding-bottom:6px !important; }
        .explore-now {
            padding-right: 0px;
            padding-bottom: 10px;
        }
    }
  </style>
</head>
<body>

<!-- Outer Wrapper -->
<table width="100%" cellpadding="0" cellspacing="0" border="0">
  <tr>
    <td align="center" style="padding:10px 0; background-color:#f2f2f8;">

      <!-- Main Container -->
      <table width="500" cellpadding="0" cellspacing="0" border="0" style="max-width:500px; width:100%; background:#ffffff; border-radius:8px; padding:20px;" class="container">

        <!-- Logo -->
        <tr>
          <td align="center" style="padding-top:24px; padding-bottom:24px;">
            <img src="https://cache.careers360.mobi/media/private/deb/deb_logo.png"
              width="200" height="58" alt="Logo" />
          </td>
        </tr>

        <!-- Greeting -->
        <tr>
          <td style="font-size:16px; font-weight:bold; line-height:1.38; color:#1f2937; padding-bottom:12px;">
            Hello {{ recipient_name }},
          </td>
        </tr>

        <!-- Intro -->
        <tr>
          <td style="font-size:14px; line-height:1.57; color:#4b5563; padding-bottom:16px;">
            {{ referrer_name }} thought you might find <b>The Daily Education Brief</b> useful and asked us to share this with you.
          </td>
        </tr>

        <!-- Highlight Box -->
        <tr>
          <td style="padding-bottom:16px;">
            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f0f6fe; border-radius:8px; border:1px solid #dcebfd; padding:20px;">
              <!-- Heading -->
              <tr>
                <td valign="top" width="24">
                  <img src="https://cache.careers360.mobi/media/private/deb/info_circle.png" width="16" height="16" alt="Info" />
                </td>
                <td style="font-size:14px; font-weight:bold; color:#111827; padding-left:8px;">What is The Daily Education Brief?</td>
              </tr>
              <!-- Description -->
              <tr>
                <td colspan="2" style="font-size:14px; color:#4b5563; line-height:1.57; padding-top:12px; padding-bottom:10px;">
                  A curated daily update for educationists — bringing together:
                </td>
              </tr>
              <!-- Bullet Points -->
              <tr>
                <td valign="top" width="24" style="padding-top:6px;">
                  <img src="https://cache.careers360.mobi/media/private/deb/circle_check.png" width="14" height="14" alt="Check" />
                </td>
                <td style="font-size:14px; color:#4b5563; line-height:1.57; padding-top:4px;">
                  Key developments in education policy and reforms
                </td>
              </tr>
              <tr>
                <td valign="top" width="24" style="padding-top:6px;">
                  <img src="https://cache.careers360.mobi/media/private/deb/circle_check.png" width="14" height="14" alt="Check" />
                </td>
                <td style="font-size:14px; color:#4b5563; line-height:1.57; padding-top:4px;">
                  Research, analysis, and expert perspectives
                </td>
              </tr>
              <tr>
                <td valign="top" width="24" style="padding-top:6px;">
                  <img src="https://cache.careers360.mobi/media/private/deb/circle_check.png" width="14" height="14" alt="Check" />
                </td>
                <td style="font-size:14px; color:#4b5563; line-height:1.57; padding-top:4px;">
                  Interviews and opinions from education leaders
                </td>
              </tr>
              <tr>
                <td valign="top" width="24" style="padding-top:6px;">
                  <img src="https://cache.careers360.mobi/media/private/deb/circle_check.png" width="14" height="14" alt="Check" />
                </td>
                <td style="font-size:14px; color:#4b5563; line-height:1.57; padding-top:4px;">
                  Reports and whitepapers by Careers360
                </td>
              </tr>
              <tr>
                <td valign="top" width="24" style="padding-top:6px;">
                  <img src="https://cache.careers360.mobi/media/private/deb/circle_check.png" width="14" height="14" alt="Check" />
                </td>
                <td style="font-size:14px; color:#4b5563; line-height:1.57; padding-top:4px;">
                  Relevant job opportunities across institutions
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <!-- Center Text -->
        <tr>
          <td align="center" style="font-size:14px; line-height:1.57; color:#6b7280; padding-bottom:20px;">
            It’s designed to help educators stay informed without the noise.
          </td>
        </tr>

        <!-- Buttons -->
        <tr>
          <td align="center" style="padding-bottom:20px;">
            <table cellpadding="0" cellspacing="0" border="0" width="100%">
              <tr>
                <td class="stack-buttons explore-now" align="center">
                  <a href="#"
                    style="display:block; background-color:#2455d1; border-radius:8px; padding:14px 0; text-decoration:none; text-align:center; width:100%;">
                    <span style="color:#ffffff; font-size:14px; font-weight:bold;">Explore Now</span>
                    <img src="https://cache.careers360.mobi/media/private/deb/arrow_right.png"
                      width="18" height="18" alt="Explore"
                      style="display:inline-block; vertical-align:middle; margin-left:6px;" />
                  </a>
                </td>

                <td class="stack-buttons" align="center">
                  <a href="#"
                    style="display:block; background-color:#ffffff; border-radius:8px; padding:13px 0; text-decoration:none; text-align:center; width:100%; border:1px solid #dcebfd;">
                    <span style="color:#2455d1; font-size:14px; font-weight:bold;">Subscribe Now</span>
                    <img src="https://cache.careers360.mobi/media/private/deb/ic_bell.png"
                      width="18" height="18" alt="Subscribe"
                      style="display:inline-block; vertical-align:middle; margin-left:6px;" />
                  </a>
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <!-- Paragraphs -->
        <tr>
          <td style="font-size:14px; line-height:1.57; color:#4b5563; padding-bottom:16px;">
            We’re building this platform thoughtfully, and your readership plays an important role in shaping what comes next.
          </td>
        </tr>

        <tr>
          <td style="font-size:14px; line-height:1.57; color:#4b5563; padding-bottom:16px;">
            Thank you for joining us.
          </td>
        </tr>

        <!-- Signature -->
        <tr>
          <td style="border-left:2px solid #2455d1; padding-left:12px;">
            <div style="font-size:14px; line-height:1.57; color:#4b5563;">Warm regards,</div>
            <div style="font-size:14px; font-weight:bold; color:#1f2937; margin-top:5px;">The Daily Education Brief Team</div>
          </td>
        </tr>

        <!-- Divider -->
        <tr>
          <td style="padding-top:20px; padding-bottom:20px;">
            <div style="height:1px; background-color:#e5e7eb;"></div>
          </td>
        </tr>

        <!-- Footer -->
        <tr>
          <td align="center" style="font-size:12px; line-height:1.5; color:#6b7280;">
            You’re receiving this email because a colleague referred you to The Daily Education Brief.
            If you’re not interested, you can ignore this email.
          </td>
        </tr>

      </table>

      <!-- Social Icons -->
      <table cellpadding="0" cellspacing="0" border="0" style="margin-top:16px; padding-bottom:30px;">
        <tr>
          <td style="padding-right:13px;"><a href="https://www.instagram.com/careers360official" target="_blank"><img src="https://cache.careers360.mobi/media/private/deb/ic_instagram.png" width="24" height="24" alt="Instagram" /></a></td>
          <td style="padding-right:13px;"><a href="https://x.com/careers360" target="_blank"><img src="https://cache.careers360.mobi/media/private/deb/ic_twitter.png" width="24" height="24" alt="Twitter" /></a></td>
          <td style="padding-right:13px;"><a href="https://www.youtube.com/user/mycareers360" target="_blank"><img src="https://cache.careers360.mobi/media/private/deb/ic_youtube.png" width="24" height="24" alt="YouTube" /></a></td>
          <td><a href="https://www.facebook.com/Careers360" target="_blank"><img src="https://cache.careers360.mobi/media/private/deb/ic_facebook.png" width="24" height="24" alt="Facebook" /></a></td>
        </tr>
      </table>

    </td>
  </tr>
</table>

</body>
</html>"""

    html_template = Template(
        template_context.get("html_content", default_html_template)
    )

    html_content = html_template.render(
        Context(
            {
                "referrer_name": referrer_name,
                "recipient_name": "there",  
            }
        )
    )

    print(to)

    return {
        "subject": subject,
        "from_email": from_email,
        "to": to,
        "bcc": bcc,
        "text_content": text_content,
        "html_content": html_content,
        "is_deb_referral": True,
    }
