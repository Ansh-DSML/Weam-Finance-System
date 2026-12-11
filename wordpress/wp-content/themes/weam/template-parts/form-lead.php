<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/form-lead.php
 * DOES: Shared lead form markup used by the Book a call and Request a pilot pages.
 * HOLDS: Fields name, email, company, locations, optional stack/message, consent, and a hidden
 *       honeypot. $args['kind'] selects the endpoint.
 */
defined('ABSPATH') || exit;
$kind = $args['kind'] ?? 'book-call';
?>
<form class="form" data-weam-form="<?php echo esc_attr($kind); ?>" novalidate>
  <label>Name<input name="name" required autocomplete="name"></label>
  <label>Work email<input name="email" type="email" required autocomplete="email"></label>
  <label>Company<input name="company" required autocomplete="organization"></label>
  <label>Number of locations<input name="locations" type="number" min="1" max="5000" required></label>
  <?php if ($kind === 'pilot') : ?>
    <label>Systems you use (comma separated)<input name="stack" placeholder="QuickBooks, ServiceTitan, Stripe"></label>
  <?php endif; ?>
  <label>Anything we should know<textarea name="message"></textarea></label>
  <input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
  <label style="display:flex;gap:10px;align-items:flex-start;font-weight:600"><input type="checkbox" name="consent" style="width:auto;height:auto;margin-top:4px">I agree to be contacted about this request.</label>
  <button class="btn btn--book" type="submit"><?php echo $kind === 'pilot' ? 'Request a pilot' : 'Book a call'; ?></button>
  <div class="form__msg" role="status" aria-live="polite"></div>
</form>
