# Design: new checkout

## Scope
- Checkout on the phone app.

## Network
- Retry forever until the request works. Payment retry without a key when the first call times out.
- Calls are fast and lightweight.

## Lifecycle
- Upload the receipt inside onPause and wait for the response.
- Keep the form in memory until submit.

## Startup budget
- Startup should be fast.

## Devices
- Tested on the latest phone only.

## Resources
- Poll the server every 3 seconds for the order status.
- Hold a wake lock forever while the cart is open.
- Load every product photo at full resolution.

## Permissions
- Request all permissions on first launch: location, contacts, camera, notifications.

## Compatibility
- Rename the field `total` to `grand_total` and update the app.
- Remove `legacy_coupon` today; old builds can show an error.

## Rollout
- Release to all users on Friday.
- Force everyone to update the moment we ship.

## Crash and health
- Crashes are low.

## Risks
- TBD: offline behaviour.
