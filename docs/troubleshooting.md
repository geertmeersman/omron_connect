# Troubleshooting

## Invalid credentials / OTP not working

- Make sure you use the **same email address** as your Omron Connect app account
- The OTP code is **8 digits** and expires after **15 minutes**
- Check that your **region** matches your account (EU for Europe, US for North America)
- Check that your **country code** is correct (BE, NL, DE, FR, ...)

## No data after setup

- Check **Settings → System → Logs** and filter on `omron_connect`
- Enable debug logging in `configuration.yaml`:
  ```yaml
  logger:
    logs:
      custom_components.omron_connect: debug
  ```
- Restart HA and try again — the first data fetch happens immediately after setup

## Card shows "Choose a device in the editor"

- Open the card editor and select your Omron Connect device from the dropdown
- If no devices appear, make sure the integration is set up and HA has been restarted

## Card shows "No data available"

- Make sure you selected a device in the card editor
- Check that the integration has sensors: **Settings → Devices & Services → Omron Connect**

## Token expired / authentication error after some time

- The access token expires after 1 hour; the integration automatically refreshes it using the refresh token
- If the refresh token also expires (after ~30 days of inactivity), you need to re-add the integration

## Re-adding the integration

1. Go to **Settings → Devices & Services → Omron Connect**
2. Click the three dots → **Delete**
3. Add the integration again — a new OTP will be sent to your email
