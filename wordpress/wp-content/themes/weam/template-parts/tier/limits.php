<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/limits.php
 * DOES: "What we are straight about": the claims and limits from the catalogue (no promise of zero discrepancies, tax outcomes, how live is live, data-access rights, regulated functions, the ledger switch, accounting policy).
 * HOLDS: Data from capabilities.json ('limits'). The over-100 page leaves out the ledger-switch card, which only applies to the 100 or fewer tier.
 */
defined('ABSPATH') || exit;
$tier = $args['tier'];
$items = array_values(array_filter(weam_cap()['limits'] ?? [], fn($l) => !($tier === 'over-100' && $l['topic'] === 'Replacing the system of record')));
?>
<section class="sec sec--ink tier-limits" id="limits"><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">Honest limits</div><h2>What we are straight about.</h2></div>
    <p>So a proposal stays accurate, these are the points we settle before any promise is made.</p></div>
  <div class="limits">
    <?php foreach ($items as $i => $l) : ?>
    <article class="limit" data-rise><span class="limit__n"><?php echo str_pad((string) ($i + 1), 2, '0', STR_PAD_LEFT); ?></span><h3><?php echo esc_html($l['topic']); ?></h3><p><?php echo esc_html($l['text']); ?></p></article>
    <?php endforeach; ?>
  </div>
</div></section>
