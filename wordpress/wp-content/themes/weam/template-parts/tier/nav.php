<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/nav.php
 * DOES: The sticky in-page bar on a tier page: jump links to each section and a switch to the other tier.
 * HOLDS: Plain links (work without script); tier.js marks the section in view with aria-current.
 */
defined('ABSPATH') || exit;
$tier = $args['tier']; $m = $args['meta'];
$links = [['how', 'How it is delivered'], ['numbers', 'In numbers'], ['features', 'All features'], [$tier === 'over-100' ? 'connectors' : 'quickbooks', $tier === 'over-100' ? 'Connectors' : 'QuickBooks parity'], ['signals', 'Alerts and reports'], ['limits', 'Honest limits'], ['faq', 'Questions']];
?>
<div class="tiernav" data-tiernav>
  <div class="wrap tiernav__in">
    <nav class="tiernav__links" aria-label="On this page"><?php foreach ($links as [$id, $label]) : ?><a href="#<?php echo esc_attr($id); ?>"><?php echo esc_html($label); ?></a><?php endforeach; ?></nav>
    <div class="tiernav__switch" role="group" aria-label="Choose a network size">
      <a href="<?php echo esc_url(home_url('/solutions/100-or-fewer/')); ?>"<?php echo $tier === '100-or-fewer' ? ' aria-current="page"' : ''; ?>>100 or fewer</a>
      <a href="<?php echo esc_url(home_url('/solutions/over-100/')); ?>"<?php echo $tier === 'over-100' ? ' aria-current="page"' : ''; ?>>Over 100</a>
    </div>
  </div>
</div>
