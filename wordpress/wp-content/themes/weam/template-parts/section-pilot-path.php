<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-pilot-path.php
 * DOES: Home section 8: the four-step pilot, the low-risk way in, drawn as a journey: one marker travels a winding road through four stops and changes shape at each (a link, a clock running back, three lines becoming one, a finished report).
 * HOLDS: Four stops (an ordered list, so the order is real for a screen reader and for visitors without script), each with its own drawn glyph. journey.js measures the stops, draws the road through them, and sends
 *       the marker along it (see assets/js/journey.js and the .route rules in sections.css). Durations are never stated (docs/CLAIMS_REGISTER.md): the timeline is confirmed on the first call.
 *       Without script the stops are simply four columns with their glyphs; with reduced motion the journey is shown finished.
 */
defined('ABSPATH') || exit;
$stops = [['Connect', 'Read-only links to three to five locations.'], ['Back-fill', 'Pull history so there is something to reconcile.'],
          ['Reconcile', 'Three-way match against jobs and deposits.'], ['Report', 'A findings report you can hand to your CFO.']];
?>
<section class="sec sec--deep" id="pilot" data-slab><div class="wrap">
  <div class="sec__head" data-lag>
    <h2>Want proof first? Start with a pilot.</h2>
    <p class="sec__lead">Three to five locations, read-only, and your own variance report at the end.</p>
  </div>
  <div class="route" data-route>
    <svg class="route__svg" aria-hidden="true" focusable="false"><path class="route__road" d=""/><path class="route__done" d=""/></svg>
    <ol class="route__stops">
      <?php foreach ($stops as $i => [$h, $t]) : ?>
        <li class="route__stop" data-stop>
          <span class="route__node" aria-hidden="true"><svg viewBox="0 0 24 24" focusable="false"><?php echo weam_route_glyph($i); ?></svg></span>
          <h3><?php echo esc_html($h); ?></h3>
          <p><?php echo esc_html($t); ?></p>
        </li>
      <?php endforeach; ?>
    </ol>
    <span class="route__rider" aria-hidden="true" data-rider data-form="1"><span class="route__core">
      <?php foreach ($stops as $i => [$h, $t]) : ?><svg class="route__g route__g--<?php echo (int) ($i + 1); ?>" viewBox="0 0 24 24" focusable="false"><?php echo weam_route_glyph($i); ?></svg><?php endforeach; ?>
    </span></span>
    <button type="button" class="route__replay" data-replay hidden>Play the journey again</button>
  </div>
  <p class="ctas ctas--start"><?php weam_ctas('pilot-path'); ?></p>
</div></section>
