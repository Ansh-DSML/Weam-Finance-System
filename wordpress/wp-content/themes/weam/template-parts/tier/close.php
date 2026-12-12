<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/close.php
 * DOES: The closing band on a tier page: a tier-specific line and the two CTAs, then a link across to the other tier.
 * HOLDS: Wording only.
 */
defined('ABSPATH') || exit;
$tier = $args['tier']; $m = $args['meta'];
get_template_part('template-parts/section-close', null, [
    'h2' => $tier === 'over-100' ? 'See how it would connect to your stack.' : 'See your numbers in the system.',
    'lede' => $tier === 'over-100' ? 'A walkthrough of how FinanceOS connects to your systems and your franchise agreement, or a read-only pilot on three to five locations.' : 'A pilot on three to five locations, then move the books over at your pace. Or keep QuickBooks and start with the layer.',
    'where' => 'tier-' . $tier, 'eyebrow' => $m['label'],
]);
