<?php
/**
 * FILE: wordpress/wp-content/themes/weam/front-page.php
 * DOES: Template for the home page: the hero followed by the conversion sections in strategy
 *       order.
 * HOLDS: get_template_part calls only. Section order: hero, leak strip, two tiers, command
 *       cards, integrations wall, calculator, pilot path, trust, FAQ, final CTA.
 */
defined('ABSPATH') || exit;
get_header();
foreach (['hero-connect', 'section-leak-strip', 'section-two-tiers', 'section-command-cards', 'section-integrations-wall',
          'section-calculator', 'section-pilot-path', 'section-trust', 'section-faq', 'section-final-cta'] as $part) {
    get_template_part('template-parts/' . $part);
}
get_footer();
