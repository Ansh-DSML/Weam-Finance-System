<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/footer-trend.php
 * DOES: Prints the big band at the top of the footer: a headline with the two calls to action, and beside it a chart card where royalty bars rise and a dark line climbs.
 * HOLDS: One inline SVG built from a list of bar heights (so the picture is data, and a test can check that the line really goes up), a label, and the sentence that says it is an illustration and not customer data. The draw-in is CSS (see base.css) and starts when motion.js marks the figure as seen;
 *       without script or with reduced motion the finished chart is simply there.
 */
defined('ABSPATH') || exit;
$bars   = [62, 84, 76, 110, 134, 126, 168, 204];            // illustrative only: no unit, no customer
$base   = 300;
$step   = 57;
$left   = 52;
$bw     = 38;
$points = [];
?>
<section class="trend-band" aria-labelledby="trend-h">
  <div class="wrap trend-band__in">
    <div class="trend-band__copy">
      <h2 id="trend-h">Let the royalty line go up.</h2>
      <p>Connect your tools once. We match every location to its bank deposits, give each gap a named owner, and you approve the money.</p>
      <div class="trend-band__cta"><?php weam_ctas('footer-band'); ?></div>
    </div>
    <figure class="trend" data-reveal>
      <div class="trend__card">
        <svg class="trend__svg" viewBox="0 0 520 340" role="img" aria-label="An illustration: eight bars rise from left to right and a dark line climbs above them, to show royalty collected going up.">
          <g class="trend__grid" aria-hidden="true">
            <?php foreach ([80, 140, 200, 260] as $y) : ?><line x1="30" x2="500" y1="<?php echo (int) $y; ?>" y2="<?php echo (int) $y; ?>"/><?php endforeach; ?>
          </g>
          <?php foreach ($bars as $i => $h) :
              $x = $left + $i * $step; $top = $base - $h; $points[] = ($x + $bw / 2) . ' ' . ($top - 22);
              $cls = 'trend__bar' . ($i === count($bars) - 1 ? ' trend__bar--last' : ''); ?>
            <rect class="<?php echo esc_attr($cls); ?>" x="<?php echo (int) $x; ?>" y="<?php echo (int) $top; ?>" width="<?php echo (int) $bw; ?>" height="<?php echo (int) $h; ?>" rx="3"/>
          <?php endforeach; ?>
          <line class="trend__axis" x1="30" x2="500" y1="<?php echo (int) $base; ?>" y2="<?php echo (int) $base; ?>"/>
          <path class="trend__line" pathLength="1" d="M<?php echo esc_attr(implode(' L', $points)); ?>"/>
          <?php $last = explode(' ', end($points)); ?>
          <circle class="trend__ring" cx="<?php echo (int) $last[0]; ?>" cy="<?php echo (int) $last[1]; ?>" r="9"/>
          <circle class="trend__dot" cx="<?php echo (int) $last[0]; ?>" cy="<?php echo (int) $last[1]; ?>" r="8"/>
        </svg>
        <span class="trend__tag" aria-hidden="true">Royalty found</span>
      </div>
      <figcaption class="trend__note">Illustration only. Not customer data.</figcaption>
    </figure>
  </div>
</section>
