from django.conf import settings


def prepare_otp_email(email: str, otp, template_context: dict = None) -> dict:
    if template_context is None:
        template_context = {}

    otp = str(otp)

    subject = template_context.get("subject", "Verify your email address")
    from_email = template_context.get("from_email", settings.SERVER_EMAIL)
    to = [email]
    otp_expiry_minutes = template_context.get("otp_expiry_minutes", 10)
    user_name = template_context.get("user_name", "User")

    otp_digits = "".join(
        f"""
        <td class="otp-box" width="37" height="52" align="center" valign="middle"
          style="border-radius:12px; border:1px solid #e5e7eb; background-color:#f9fafb;">
          <span class="otp-text" style="font-size:20px; font-weight:bold; color:#000;">{d}</span>
        </td>
        <td width="10"></td>
        """
        for d in otp
    )

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Email Verification</title>

  <style>
    body {{
      margin: 0;
      padding: 0;
      background-color: #f2f2f8;
      font-family: Arial, Helvetica, sans-serif;
    }}

    img {{
      border: 0;
      outline: none;
      text-decoration: none;
      display: block;
    }}

    table {{
      border-collapse: collapse;
    }}

    @media screen and (max-width: 480px) {{
      .container {{
        width: 100% !important;
      }}

      .padding-mobile {{
        padding-left: 15px !important;
        padding-right: 15px !important;
      }}

      .otp-box {{
        width: 38px !important;
        height: 52px !important;
      }}

      .otp-text {{
        font-size: 18px !important;
      }}

      .heading-text {{
        font-size: 20px !important;
      }}
    }}
  </style>
</head>

<body>

  <!-- Background Wrapper -->
  <table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#f2f2f8">
    <tr>
      <td align="center" style="padding:10px;">

        <!-- Main Container -->
        <table class="container" width="500" cellpadding="0" cellspacing="0" border="0" bgcolor="#ffffff" style="border-radius:8px;">
          
          <!-- Logo -->
          <tr>
            <td align="center" style="padding:24px 20px 24px 20px;">
              <img src="https://cache.careers360.mobi/media/private/deb/deb_logo.png" width="200" height="58" alt="Company Logo" style="display:block;">
            </td>
          </tr>

          <!-- Blue Header Section -->
          <tr>
            <td bgcolor="#2455d1" style="padding:20px; text-align:center;">

              <!-- Icon Row -->
              <table align="center" cellpadding="0" cellspacing="0" border="0">
                <tr>
                    <td>
                        <table width="28" cellpadding="0" cellspacing="0" border="0">
                            <tr>
                            <td height="1" bgcolor="#c1ddfc" style="font-size:0; line-height:0;">
                                &nbsp;
                            </td>
                            </tr>
                        </table>
                    </td>
                  <td width="10"></td>
                  <td>
                    <img src="https://cache.careers360.mobi/media/private/deb/ic_mail.png" width="16" height="16" alt="Mail">
                  </td>
                  <td width="10"></td>
                    <td>
                        <table width="28" cellpadding="0" cellspacing="0" border="0">
                            <tr>
                            <td height="1" bgcolor="#c1ddfc" style="font-size:0; line-height:0;">
                                &nbsp;
                            </td>
                            </tr>
                        </table>
                    </td>
                </tr>
              </table>

              <!-- Spacing -->
              <table width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr><td height="12"></td></tr>
              </table>

              <div style="font-size:14px; letter-spacing:1.68px; line-height:1.57; color:#c1ddfc;">
                Thanks for Subscribing!
              </div>

              <table width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr><td height="8"></td></tr>
              </table>

              <div class="heading-text" style="font-size:24px; font-weight:bold; letter-spacing:-0.48px; line-height:1.25; color:#f0f6fe;">
                Verify your email address
              </div>

            </td>
          </tr>

          <!-- Greeting -->
          <tr>
            <td class="padding-mobile" style="padding:20px 20px 0px 20px;">
              <p style="margin:0; font-weight:bold; font-size:16px; line-height:1.38; color:#1f2937;">
               Hello  {user_name},
              </p>
            </td>
          </tr>

          <!-- Message -->
          <tr>
            <td class="padding-mobile" style="padding:16px 20px 0px 20px; font-size:14px; line-height:1.57; color:#4b5563;">
              Thanks for subscribing to
              <span style="font-weight:bold; color:#1f2937;">The Daily Education Brief</span> <span style="display:inline-block; margin-left:2px; line-height:14px;margin-bottom: -3px;">🎉</span>. Please verify your email address to start receiving it daily.
            </td>
          </tr>

          <!-- Verification Code Heading -->
          <tr>
            <td align="center" style="padding:28px 20px 0px 20px;">
              <p style="margin:0; font-size:14px; font-weight:bold; color:#1f2937;">
                Your verification code
              </p>
            </td>
          </tr>

          <tr>
  <td align="center" style="padding:16px 20px 0px 20px;">
    <table cellpadding="0" cellspacing="0" border="0" align="center" style="border-collapse:separate;">
      <tr>
        {otp_digits}
      </tr>
    </table>
  </td>
</tr>


          <!-- Info Text -->
          <tr>
            <td class="padding-mobile" style="padding:28px 20px 0px 20px; font-size:14px; line-height:1.57; color:#4b5563;">
            This {len(otp)}-digit code is valid for the next {otp_expiry_minutes} minutes. For your security, please don’t share it with anyone.
            </td>
          </tr>

          <tr>
            <td class="padding-mobile" style="padding:20px 20px 0px 20px; font-size:14px; line-height:1.57; color:#4b5563;">
              If you didn’t request this subscription, you can safely ignore this email.
            </td>
          </tr>

          <!-- Signature Block -->
          <tr>
            <td class="padding-mobile" style="padding:28px 20px 0px 20px;">
              <table width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td style="border-left:2px solid #2455d1; padding-left:12px;">
                    <p style="margin:0; font-weight:bold; font-size:14px; color:#1f2937;">
                      The Daily Education Brief
                    </p>
                    <p style="margin:6px 0 0 0; font-size:14px; color:#4b5563;">
                      by Careers360
                    </p>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- Bottom Space -->
          <tr>
            <td height="30"></td>
          </tr>

        </table>

        <!-- Social Icons -->
        <table cellpadding="0" cellspacing="0" border="0" align="center" style="margin-top:16px;">
          <tr>
            <td style="padding-right:13px;">
              <a href="https://www.instagram.com/careers360official" target="_blank">
                <img src="https://cache.careers360.mobi/media/private/deb/ic_instagram.png" width="24" height="24" alt="Instagram">
              </a>
            </td>
            <td style="padding-right:13px;">
              <a href="https://x.com/careers360" target="_blank">
                <img src="https://cache.careers360.mobi/media/private/deb/ic_twitter.png" width="24" height="24" alt="Twitter">
              </a>
            </td>
            <td style="padding-right:13px;">
              <a href="https://www.youtube.com/user/mycareers360" target="_blank">
                <img src="https://cache.careers360.mobi/media/private/deb/ic_youtube.png" width="24" height="24" alt="YouTube">
              </a>
            </td>
            <td>
              <a href="https://www.facebook.com/Careers360" target="_blank">
                <img src="https://cache.careers360.mobi/media/private/deb/ic_facebook.png" width="24" height="24" alt="Facebook">
              </a>
            </td>
          </tr>
        </table>

        <!-- Bottom Padding -->
        <table width="100%" cellpadding="0" cellspacing="0" border="0">
          <tr><td height="30"></td></tr>
        </table>

      </td>
    </tr>
  </table>

</body>
</html>
"""

    text_content = (
        f"Hello {user_name},\n\n"
        f"Your OTP is: {otp}\n"
        f"This OTP will expire in {otp_expiry_minutes} minutes.\n"
        f"Please do not share this OTP with anyone."
    )

    return {
        "subject": subject,
        "from_email": from_email,
        "to": to,
        "text_content": text_content,
        "html_content": html_content,
        "otp": True,
    }
