<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-calculator.php
 * DOES: Home section 7: the interactive leakage and hours-saved calculator.
 * HOLDS: Four sliders (each with a readable value, min/max scale and a screen-reader value text), the result panel (expected figure, likely range, hours, best way in),
 *       a "How this is calculated" disclosure, and both calls to action (the suggested one is highlighted). The panel starts with the default scenario already written
 *       in, so nothing flashes or jumps; the maths happens in the calculator service and calculator.js only calls it. The default figures here must equal the service's
 *       answer for the default sliders (a test checks it).
 */
defined('ABSPATH') || exit;
$sliders = [
    ['locations', 'Locations', 10, 500, 5, 120, '120', 'locations'],
    ['avg_unit_revenue', 'Average annual sales per unit', 500000, 3000000, 50000, 900000, '$900,000', 'per location per year'],
    ['royalty_rate_pct', 'Royalty rate', 3, 12, 0.5, 6, '6%', 'percent'],
    ['close_days', 'Current month-end close (days)', 5, 30, 1, 20, '20', 'days'],
];
$scale = fn(string $name, $v): string => $name === 'avg_unit_revenue' ? '$' . number_format((int) $v) : ($name === 'royalty_rate_pct' ? $v . '%' : (string) $v);
?>
<section class="sec sec--cream" id="calculator"><div class="wrap" data-weam-calc>
  <div class="sec__head" data-lag><h2>What could be slipping through?</h2>
  <p class="sec__lead">Move four sliders. See an estimate for your network.</p></div>
  <div class="calc">
    <div class="calc__in">
      <?php foreach ($sliders as [$name, $label, $min, $max, $step, $val, $shown, $unit]) : $id = "c-$name"; ?>
        <div class="calc__field">
          <div class="calc__top"><label for="<?php echo esc_attr($id); ?>"><?php echo esc_html($label); ?></label><output for="<?php echo esc_attr($id); ?>" data-out-for="<?php echo esc_attr($name); ?>"><?php echo esc_html($shown); ?></output></div>
          <input id="<?php echo esc_attr($id); ?>" type="range" name="<?php echo esc_attr($name); ?>" min="<?php echo esc_attr((string) $min); ?>" max="<?php echo esc_attr((string) $max); ?>" step="<?php echo esc_attr((string) $step); ?>" value="<?php echo esc_attr((string) $val); ?>" aria-describedby="<?php echo esc_attr($id); ?>-scale" data-unit="<?php echo esc_attr($unit); ?>">
          <div class="calc__scale" id="<?php echo esc_attr($id); ?>-scale"><span><span class="sr-only">Minimum </span><?php echo esc_html($scale($name, $min)); ?></span><span><span class="sr-only">Maximum </span><?php echo esc_html($scale($name, $max)); ?></span></div>
        </div>
      <?php endforeach; ?>
    </div>
    <div class="calc__out" aria-live="off">
      <p class="calc__lab">Estimated annual leakage</p>
      <div class="calc__big" data-out="leak">$64,800</div>
      <p class="calc__range" data-out="range">Likely range $32,400 to $97,200</p>
      <dl><dt>Finance hours reclaimed</dt><dd data-out="hours">~50 hrs / quarter</dd><dt>Best way in</dt><dd data-out="path">Intelligence layer on top of your systems</dd></dl>
      <p class="sr-only" role="status" aria-live="polite" data-out="announce"></p>
      <details class="calc__how">
        <summary>How this is calculated</summary>
        <ol class="calc__steps" data-out="formula"><li>Turn on JavaScript to see the working for your numbers.</li></ol>
        <p class="calc__note" data-out="note">Illustrative estimate assuming 1% of royalty-bearing sales go unreported. Your real figure comes from the pilot.</p>
      </details>
      <p class="calc__rec" data-out="rec" hidden></p>
      <div class="calc__ctas"><?php weam_cta('book', 'calculator'); weam_cta('pilot', 'calculator'); ?></div>
    </div>
  </div>
</div></section>
