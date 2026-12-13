<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/slot-art.php
 * DOES: Draws the picture that fills an image space until the owner supplies a real file: a coded illustration in the site's own colours, so no space is ever left blank.
 * HOLDS: Two drawings chosen by $args['kind']: "grid" (many locations on one screen, for the plan for over 100 locations) and "desk" (one owner, one screen, for the plan for up to 100 locations).
 *       (The three screens beside "Three moves" are in step-screen.php.) Each is one inline SVG with a text label, no number and no claim. A real file in assets/img/slots/ always
 *       wins over the drawing (weam_slot() in inc/template-tags.php decides), so adding the owner's own picture later replaces it without touching code.
 */
defined('ABSPATH') || exit;
$kind = (string) ($args['kind'] ?? '');
if ($kind === 'grid') :
    $gaps = [9, 23, 40, 58, 71]; ?>
<svg class="art" viewBox="0 0 600 400" role="img" aria-label="An illustration of many locations on one screen: a grid of dots, most matched and a few flagged in red." preserveAspectRatio="xMidYMid slice">
  <?php for ($n = 0; $n < 84; $n++) :
      $x = 40 + ($n % 14) * 40; $y = 48 + intdiv($n, 14) * 40; $gap = in_array($n, $gaps, true); ?>
    <circle class="<?php echo $gap ? 'art-red' : 'art-dot'; ?>" cx="<?php echo (int) $x; ?>" cy="<?php echo (int) $y; ?>" r="7"/>
    <?php if ($n === $gaps[2]) : ?><circle class="art-ring" cx="<?php echo (int) $x; ?>" cy="<?php echo (int) $y; ?>" r="15"/><?php endif; ?>
  <?php endfor; ?>
  <rect class="art-paper" x="40" y="298" width="360" height="78" rx="8"/>
  <text class="art-text art-h" x="62" y="332">Every location on one screen</text>
  <text class="art-muted" x="62" y="358">A gap gets an owner, not an email chain.</text>
</svg>
<?php elseif ($kind === 'desk') : ?>
<svg class="art" viewBox="0 0 600 400" role="img" aria-label="An illustration of one owner and one screen: three locations, two matched and one that needs a look, and an Approve button." preserveAspectRatio="xMidYMid slice">
  <rect class="art-paper" x="70" y="44" width="460" height="312" rx="12"/>
  <text class="art-text art-h" x="98" y="90">Your locations</text>
  <line class="art-line" x1="70" x2="530" y1="110" y2="110"/>
  <circle class="art-ink" cx="108" cy="148" r="14"/><path class="art-tick" d="M101 148 L106 153 L116 142"/><text class="art-text" x="138" y="155">Location A matched</text>
  <circle class="art-red" cx="108" cy="204" r="14"/><rect class="art-on-ink" x="106" y="196" width="4" height="10" rx="1"/><rect class="art-on-ink" x="106" y="209" width="4" height="4" rx="1"/><text class="art-text art-b" x="138" y="211">Location B needs a look</text>
  <circle class="art-ink" cx="108" cy="260" r="14"/><path class="art-tick" d="M101 260 L106 265 L116 254"/><text class="art-text" x="138" y="267">Location C matched</text>
  <rect class="art-ink" x="368" y="294" width="134" height="42" rx="6"/><text class="art-text art-b art-on-ink" x="435" y="321" text-anchor="middle">Approve</text>
</svg>
<?php endif;
