<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-leak-strip.php
 * DOES: Prints the cost of the gap: a short promise and three figures, each with its footnote. The demo match itself is shown in the hero.
 * HOLDS: Figures from weam_leak_stats(); the ones that are plain dollar amounts count up once (motion.js). Every figure is an example, and the footnote says so.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--ink" id="leak"><div class="wrap">
  <div class="sec__head">
    <h2>The gap nobody checks is the one that costs you.</h2>
    <p class="sec__lead">Royalties are paid on what each franchisee reports. Almost nobody matches that report to the jobs and the deposits until it is too late.</p>
  </div>
  <div class="stats">
    <?php foreach (weam_leak_stats() as $s) : $counts = (bool) preg_match('/^\$[\d,]+$/', $s['big']); ?>
      <div class="stat"><b<?php echo $counts ? ' data-count' : ''; ?>><?php echo esc_html($s['big']); ?></b><h3><?php echo esc_html($s['title']); ?></h3><small><?php echo esc_html($s['note']); ?></small></div>
    <?php endforeach; ?>
  </div>
  <p class="more"><a class="go" href="#how">See how we find it</a></p>
</div></section>
