<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-tier.php
 * DOES: Page template for the two tier pages, /solutions/100-or-fewer/ and /solutions/over-100/: what FinanceOS delivers to a brand of that size, feature by feature.
 * HOLDS: The slug picks the tier. Order: hero, in-page nav, how it is delivered (animated diagram), numbers, capability chart, the feature explorer (search, filter, 23 modules),
 *       QuickBooks parity (100 or fewer) or the connector catalogue (over 100), what gets flagged / measured / produced, honest limits, FAQ, closing band.
 *       All data comes from inc/capabilities.php; the sections are in template-parts/tier/.
 */
/* Template Name: Tier page (100 or fewer / over 100) */
defined('ABSPATH') || exit;
$tier = weam_tier_key((string) get_post_field('post_name', get_queried_object_id()));
$m = weam_tier_meta($tier);
$t = weam_tier_modules($tier);
$ctx = ['tier' => $tier, 'meta' => $m, 'data' => $t];
get_header();
get_template_part('template-parts/page-hero', null, [
    'crumbs' => [['Home', home_url('/')], ['Solutions by scale', home_url('/solutions/')], [$m['label'], '']],
    'eyebrow' => $m['eyebrow'], 'h1' => $m['h1'], 'lede' => $m['lede'], 'class' => 'ph--tier ph--' . $tier,
    'facts' => [['Features', (string) $t['total']], ['Modules', (string) $t['modules_n']], ['Delivered as', $tier === 'over-100' ? 'Overlay on your systems' : 'Native platform'], ['Who it is for', $m['who']]],
]);
get_template_part('template-parts/tier/nav', null, $ctx);
get_template_part('template-parts/tier/how', null, $ctx);
get_template_part('template-parts/tier/stats', null, $ctx);
get_template_part('template-parts/tier/chart', null, $ctx);
get_template_part('template-parts/tier/explorer', null, $ctx);
get_template_part('template-parts/tier/' . ($tier === 'over-100' ? 'connectors' : 'quickbooks'), null, $ctx);
get_template_part('template-parts/tier/signals', null, $ctx);
get_template_part('template-parts/tier/limits', null, $ctx);
get_template_part('template-parts/tier/faq', null, $ctx);
get_template_part('template-parts/tier/close', null, $ctx);
get_footer();
