<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/form-lead.php
 * DOES: Shared lead form used by the Book a call and Request a pilot pages: fields, privacy line, "what happens next" and the thank-you panel.
 * HOLDS: Fields name, email, company, locations, (pilot) stack, optional message, consent, and a hidden honeypot. Each field has its own error line
 *       tied to it with aria-describedby; an error summary and a success panel are filled by forms.js. $args['kind'] ('book-call' | 'pilot') selects the endpoint.
 */
defined('ABSPATH') || exit;
$kind    = ($args['kind'] ?? 'book-call') === 'pilot' ? 'pilot' : 'book-call';
$booking = weam_booking_url();
$steps   = $kind === 'pilot'
    ? ['We reply to agree which three to five locations to start with.', 'You connect your systems read-only. Nothing is changed in them.', 'You get your own variance report at the end.']
    : ['We email you to confirm a time.', 'On the call we walk through the platform using your numbers.', 'You decide whether a pilot makes sense.'];

/** One labelled field with its own error line. */
$field = function (string $name, string $label, array $attrs = [], string $tag = 'input', string $hint = '') use ($kind): void {
    $id = "f-$name";
    $req = !empty($attrs['required']);
    $attrs += ['id' => $id, 'name' => $name, 'aria-describedby' => trim(($hint ? "$id-hint " : '') . "$id-err")];
    if ($req) { $attrs['aria-required'] = 'true'; }
    $html = '';
    foreach ($attrs as $k => $v) {
        $html .= $v === true ? ' ' . esc_attr($k) : sprintf(' %s="%s"', esc_attr($k), esc_attr((string) $v));
    }
    echo '<div class="field" data-field="' . esc_attr($name) . '">';
    echo '<label for="' . esc_attr($id) . '">' . esc_html($label) . ($req ? ' <span class="field__req" aria-hidden="true">*</span>' : '') . '</label>';
    if ($hint) { echo '<p class="field__hint" id="' . esc_attr($id) . '-hint">' . esc_html($hint) . '</p>'; }
    echo $tag === 'textarea' ? "<textarea$html></textarea>" : "<input$html>";
    echo '<p class="field__err" id="' . esc_attr($id) . '-err" hidden></p></div>';
};
?>
<div class="formgrid">
<div class="formwrap" data-weam-formwrap>
  <form class="form" data-weam-form="<?php echo esc_attr($kind); ?>" novalidate aria-label="<?php echo $kind === 'pilot' ? 'Request a pilot' : 'Book a call'; ?>">
    <div class="form__summary" data-summary role="alert" tabindex="-1" hidden>
      <p class="form__summary-title" data-summary-title>Please fix the highlighted fields.</p>
      <ul data-summary-list></ul>
    </div>
    <p class="form__note">Fields marked <span aria-hidden="true">*</span><span class="sr-only">with an asterisk</span> are required.</p>
    <?php
    $field('name', 'Name', ['required' => true, 'autocomplete' => 'name', 'maxlength' => 120]);
    $field('email', 'Work email', ['required' => true, 'type' => 'email', 'autocomplete' => 'email', 'inputmode' => 'email', 'maxlength' => 254]);
    $field('company', 'Company', ['required' => true, 'autocomplete' => 'organization', 'maxlength' => 160]);
    $field('locations', 'Number of locations', ['required' => true, 'type' => 'number', 'min' => 1, 'max' => 5000, 'inputmode' => 'numeric'], 'input', 'A rough number is fine.');
    if ($kind === 'pilot') {
        $field('stack', 'Systems you use', ['placeholder' => 'QuickBooks, ServiceTitan, Stripe', 'maxlength' => 400], 'input', 'Separate with commas.');
    }
    $field('message', 'Anything we should know', ['maxlength' => 2000, 'rows' => 4], 'textarea');
    ?>
    <div class="hp" aria-hidden="true"><input name="website" tabindex="-1" autocomplete="off"></div>
    <div class="field field--check" data-field="consent">
      <label class="check"><input type="checkbox" id="f-consent" name="consent" required aria-required="true" aria-describedby="f-consent-err"><span>I agree to be contacted about this request. <span class="field__req" aria-hidden="true">*</span></span></label>
      <p class="field__err" id="f-consent-err" hidden></p>
    </div>
    <p class="form__privacy" data-legal="privacy">We use your details to reply to this request. How we handle them is in our <a href="<?php echo esc_url(home_url('/privacy/')); ?>">privacy notice</a>.</p>
    <button class="btn <?php echo $kind === 'pilot' ? 'btn--pilot' : 'btn--book'; ?>" type="submit"><?php echo $kind === 'pilot' ? 'Request a pilot' : 'Book a call'; ?></button>
    <div class="form__msg" data-msg role="status" aria-live="polite"></div>
  </form>

  <div class="form__done" data-done hidden>
    <h2 class="form__done-title" data-done-title tabindex="-1">Thanks, we have your request</h2>
    <p data-done-msg></p>
    <p data-done-email></p>
    <?php if ($booking) : ?><p><a class="btn btn--outline" href="<?php echo esc_url($booking); ?>" rel="noopener" data-booking>Choose a time now</a></p><?php endif; ?>
  </div>
</div>

<aside class="next" aria-labelledby="next-title">
  <h2 id="next-title" class="next__title">What happens next</h2>
  <ol class="next__steps"><?php foreach ($steps as $s) : ?><li><?php echo esc_html($s); ?></li><?php endforeach; ?></ol>
</aside>
</div>
