<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-calculator.php
 * DOES: Home section 6: the interactive leakage and hours-saved calculator.
 * HOLDS: Four sliders and the result panel. Maths happens in the calculator service; calculator.js only calls it.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--blush" id="calculator"><div class="wrap" data-weam-calc>
  <div class="sec__eyebrow">Try it with your numbers</div>
  <h2>What could be slipping through?</h2>
  <div class="calc">
    <div>
      <label>Locations <output for="locations"></output></label><input type="range" name="locations" min="10" max="500" step="5" value="120">
      <label>Average annual sales per unit <output for="avg_unit_revenue"></output></label><input type="range" name="avg_unit_revenue" min="500000" max="3000000" step="50000" value="900000">
      <label>Royalty rate <output for="royalty_rate_pct"></output></label><input type="range" name="royalty_rate_pct" min="3" max="12" step="0.5" value="6">
      <label>Current month-end close (days) <output for="close_days"></output></label><input type="range" name="close_days" min="5" max="30" step="1" value="20">
    </div>
    <div class="calc__out">
      <div>Estimated annual leakage</div>
      <div class="calc__big" data-out="leak">$0</div>
      <dl><dt>Finance hours reclaimed</dt><dd data-out="hours">-</dd><dt>Best way in</dt><dd data-out="path">-</dd></dl>
      <p class="calc__note" data-out="note"></p>
      <?php weam_cta('pilot', 'calculator'); ?>
    </div>
  </div>
</div></section>
