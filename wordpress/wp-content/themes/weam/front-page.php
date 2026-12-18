<?php
/**
 * FILE: wordpress/wp-content/themes/weam/front-page.php
 * DOES: Template for the home page: the hero followed by the conversion sections in strategy
 *       order.
 * HOLDS: get_template_part calls only. Funnel order: hook (hero), the two plan cards, the cost of the status quo, how it works, the services (a scrolling deck of postcards, three leads first),
 *       calculator, pilot path, trust, FAQ, a marquee of the four promises (the drum roll), then the closing section. The Sections navigator and the footer follow from footer.php.
 */
defined('ABSPATH') || exit;
get_header();
foreach (['hero-connect', 'section-paths', 'section-leak-strip', 'section-how', 'section-command-cards',
          'section-calculator', 'section-pilot-path', 'section-trust', 'section-faq', 'section-marquee', 'section-final-cta'] as $part) {
    get_template_part('template-parts/' . $part);
}
get_footer();
