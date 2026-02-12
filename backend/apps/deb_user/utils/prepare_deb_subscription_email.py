from django.conf import settings
from django.template import Template, Context


def prepare_deb_subscription_email(
    email: str,
    template_context: dict = None,
) -> dict:
    """
    Prepares The Daily Education Brief subscription email
    for a single recipient.

    Args:
        email (str): Recipient email.
        template_context (dict, optional): Context for template overrides.

    Returns:
        dict: Email payload for mailer service.
    """

    if template_context is None:
        template_context = {}

    subscriber_name = template_context.get("subscriber_name", "there")

    subject = template_context.get(
        "subject",
        "Welcome to The Daily Education Brief",
    )

    from_email = template_context.get(
        "from_email",
        settings.SERVER_EMAIL,
    )

    # Single recipient → TO only
    to = [email]

    text_content = template_context.get(
        "text_content",
        (
            f"Hello {subscriber_name},\n\n"
            "Thank you for subscribing to The Daily Education Brief.\n\n"
            "You’ll now receive curated daily updates covering education policy, "
            "research, expert opinions, and relevant opportunities.\n\n"
            "— The Daily Education Brief Team"
        ),
    )

    
    default_html_template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>The Daily Education Brief</title>
<style>
  body { margin:0; padding:0; font-family: Arial, Helvetica, sans-serif; background-color:#f2f2f8; }
  img { display:block; border:0; outline:none; }
  a { text-decoration:none; color:inherit; }
  .explore-btn {
    width: 288px;
  }
  @media screen and (max-width:480px) {
    .container { width:100% !important; padding:15px !important; }
    .explore-btn { width:100% !important; }

    .card-image { margin-bottom:12px !important; width:100% !important; height:auto !important; }
    .left-line { width:12px !important; height:auto !important; }
    .our-aim { margin-left:0 !important; padding:12px !important; height:auto !important; }
    .highlight-item td { display:block !important; width:100% !important; margin-bottom:6px; }
    .desktop-card { display:none !important; }
  .mobile-card { display:table-row !important; }
  .button-refer td { width:100% !important; display:block !important; text-align:center !important; }
}
  
</style>
</head>
<body>
<table width="100%" cellpadding="0" cellspacing="0" bgcolor="#f2f2f8">
  <tr>
    <td align="center">
      <!-- Container -->
      <table class="container" width="500" cellpadding="0" cellspacing="0" bgcolor="#ffffff" style="border-radius:8px; padding:20px; margin-top: 10px;">
        <!-- Logo -->
        <tr>
          <td align="center" style="padding:24px 0;">
            <img src="https://cache.careers360.mobi/media/private/deb/deb_logo.png" width="200" height="58" alt="Company Logo">
          </td>
        </tr>

        <!-- Greeting -->
        <tr>
          <td>
            <p style="margin:0; font-weight:bold; font-size:16px; line-height:1.38; color:#1f2937;">Hello {{ subscriber_name }},</p>
            <p style="margin:16px 0 16px 0;font-size:14px;line-height:1.57;color:#4b5563;">
                Thank you for subscribing to <strong>The Daily Education Brief</strong>
                <img src="https://fonts.gstatic.com/s/e/notoemoji/16.0/1f389/72.png"
                    width="16"
                    height="16"
                    alt="🎉"
                    style="display:inline-block; vertical-align:middle; margin-left:0px; margin-top: -5px;">
                .
            </p>
            <p style="margin:0; font-size:14px; line-height:1.57; color:#4b5563;">At Careers360, we’ve consistently seen how fragmented education news and insights are — spread across sources, formats, and agendas. The Daily Education Brief is our effort to bring everything that matters to educationists into one reliable, curated destination.</p>
          </td>
        </tr>

        <!-- Our Aim -->
        <tr>
          <td style="padding-top:16px;">
            <table width="100%" cellpadding="0" cellspacing="0">
              <tr>
  <td class="our-aim" bgcolor="#f0f6fe" style="
  border-left: solid 4px #2455d1; border-radius:8px; padding:0 20px; height:106px; vertical-align:middle; left:-5px;">
    <p style="margin:0; font-size:14px; font-weight:bold; color:#4b5563;">
      Our aim is straightforward:<br>
      <span style="font-weight:normal; margin-top:10px; display:block; line-height:1.57;">
        to help teachers, administrators, policymakers, and education leaders stay informed with clarity and context — without the noise.
      </span>
    </p>
  </td>
</tr>
            </table>
          </td>
        </tr>

        <!-- Highlights -->
        <tr>
          <td style="padding-bottom:16px; padding-top: 20px;">
            <span style="font-size:14px; font-weight:bold; color:#111827; padding-left:8px;">Here’s what you’ll receive:</span>
            <table width="100%" cellpadding="0" cellspacing="5">
             
              <!-- Bullet Points -->
              <tr>
                <td valign="top" width="24" style="padding-top:6px;">
                  <img src="https://cache.careers360.mobi/media/private/deb/circle_check.png" width="14" height="14" alt="Check" />
                </td>
                <td style="font-size:14px; color:#4b5563; line-height:1.57; padding-top:4px;">
                  Key education policy and reform updates
                </td>
              </tr>
              <tr>
                <td valign="top" width="24" style="padding-top:6px;">
                  <img src="https://cache.careers360.mobi/media/private/deb/circle_check.png" width="14" height="14" alt="Check" />
                </td>
                <td style="font-size:14px; color:#4b5563; line-height:1.57; padding-top:4px;">
                  Research-backed insights and analysis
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
                  Reports and whitepapers powered by Careers360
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


        <!-- Explore Button -->
        <tr>
          <td style="padding-top:4px;" align="left">
            <table class="explore-btn" cellpadding="0" cellspacing="0">
              <tr>
                <td  bgcolor="#2455d1" style="height:46px; text-align:center; font-weight:bold; font-size:14px; border-radius:8px; color:#fff;">
                  Explore The Daily Education Brief
                  <img src="https://cache.careers360.mobi/media/private/deb/arrow_right.png" width="18" height="18" alt="Explore" style="display:inline; vertical-align:middle; margin-left:6px;">
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <!-- Info Card -->
        <tr>
  <td style="padding-top:20px;">
    <table width="100%" cellpadding="0" cellspacing="0" bgcolor="#f7f2e6" style="border-radius:12px;">
      <!-- Desktop view: Image + Content side by side -->
      <tr class="desktop-card">
        <!-- Image -->
        <td width="96" style="padding:20px;" valign="top">
          <img src="https://cache.careers360.mobi/media/private/deb/deb_illustration.png" width="96" height="132" style="display:block; width:96px; height:132px;" alt="Card Image">
        </td>
        <!-- Content -->
        <td style="padding:20px 20px 20px 0;" valign="top">
          <p style="margin:0; font-weight:bold; font-size:16px; color:#7c5905; line-height:1.3;">Know a colleague who’d find this useful? Refer a colleague</p>
          <p style="margin:12px 0 12px 0; font-size:13px; color:#6b7280; line-height:1.5;">Help your colleagues stay updated with the latest education policies, exam updates, and insights.</p>
          <table cellpadding="0" cellspacing="0" border="0" width="145" style="border-radius:6px; background-color:#7c5905;">
            <tr>
              <td align="center" height="32" style="font-weight:bold; font-size:14px; color:#ffffff;">
                Refer a Colleague
              </td>
            </tr>
          </table>
        </td>
      </tr>

      <!-- Mobile view: Image on top, content below -->
      <tr class="mobile-card" style="display:none;">
        <td width="100%" style="padding:20px;" valign="top">
          <img src="https://cache.careers360.mobi/media/private/deb/deb_illustration.png" width="96" height="132" style="display:block; width:96px; height:132px;" alt="Card Image">
        </td>
      </tr>
      <tr class="mobile-card" style="display:none;">
        <td width="100%" style="padding:0 20px 20px 20px;" valign="top" bgcolor="#f7f2e6">
          <p style="margin:0; font-weight:bold; font-size:16px; color:#7c5905; line-height:1.3;">Know a colleague who’d find this useful? Refer a colleague</p>
          <p style="margin:12px 0 12px 0; font-size:13px; color:#6b7280; line-height:1.5;">Help your colleagues stay updated with the latest education policies, exam updates, and insights.</p>
          <table cellpadding="0" cellspacing="0" border="0" width="145" style="border-radius:6px; background-color:#7c5905;">
            <tr>
              <td align="center" height="32" style="font-weight:bold; font-size:14px; color:#ffffff;">
                Refer a Colleague
              </td>
            </tr>
          </table>
        </td>
      </tr>
    </table>
  </td>
</tr>

<!-- Responsive stacking for mobile -->
<!--[if mso]>
<style>
  .stack-mobile { display:block !important; width:100% !important; }
  .stack-image { width:100% !important; height:auto !important; }
</style>
<![endif]-->
<style>
@media screen and (max-width:480px){
  .info-card-inner tr { display:block !important; width:100% !important; }
  .info-card-inner td { display:block !important; width:100% !important; padding:12px 0 !important; }
  .info-card-inner img { width:100% !important; height:auto !important; margin-bottom:12px !important; }
  .button-refer td { width:100% !important; display:block !important; text-align:center !important; }
}
</style>


        <!-- Footer -->
        <tr>
          <td style="padding-top:20px; font-size:14px; line-height:1.57; color:#4b5563; padding-bottom:16px;">
            <p style="margin:0;">We’re building this platform thoughtfully, and your readership plays an important role in shaping what comes next.</p>
            <p style="margin:12px 0 0 0;">Thank you for joining us.</p>
          </td>
        </tr>

       <!-- Signature -->
        <tr>
          <td style="border-left:2px solid #2455d1; padding-left:12px;">
            <div style="font-size:14px; line-height:1.57; color:#4b5563;">Warm regards,</div>
            <div style="font-size:14px; font-weight:bold; color:#1f2937; margin-top:5px;">Maheshwer Peri <span style="font-weight: normal;">(Chairman &amp; Founder)</span></div>
          </td>
        </tr>

        <!-- Divider -->
        <tr>
          <td style="padding-top: 20px"><hr style="border:none; height:1px; background-color:#e5e7eb;"></td>
        </tr>

        <!-- Disclaimer -->
        <tr>
          <td align="center" style="font-size:12px; color:#6b7280;">You’re receiving this email because you subscribed to The Daily Education Brief.</td>
        </tr>
      </table>

      <!-- Social Icons -->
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
                "subscriber_name": subscriber_name,
            }
        )
    )

    return {
        "subject": subject,
        "from_email": from_email,
        "to": to,
        "text_content": text_content,
        "html_content": html_content,
        "is_deb_subscription": True,
    }
