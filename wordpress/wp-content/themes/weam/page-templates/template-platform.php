<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-platform.php
 * DOES: Page template for /platform/: the six command cards, each linking to its own product page.
 * HOLDS: The same card section as the home page (so the two can never disagree), a short lead-in, and the closing pair of calls to action.
 */
/* Template Name: Platform */
defined('ABSPATH') || exit;
$d = weam_page_data('platform');
$cards = array_map(fn($c) => [$c['title'], $c['kpi'], '#card-' . $c['slug']], weam_command_cards());
get_header();
get_template_part('template-parts/page-hero', null, [
    'crumbs' => [['Home', home_url('/')], ['Platform', '']], 'eyebrow' => 'The platform', 'h1' => 'Six jobs. One platform.',
    'lede' => 'Open any card to see it working on example data.', 'answer' => (string) ($d['answer'] ?? ''),
    'aside' => ['title' => 'The six cards', 'items' => $cards], 'class' => 'pp',
]);
get_template_part('template-parts/section-command-cards');
get_template_part('template-parts/section-flow');
get_template_part('template-parts/section-trust');
get_template_part('template-parts/section-close', null, ['h2' => 'Not sure where to start?', 'lede' => 'Pick the fastest proof, or walk us through your franchise agreement and stack.', 'where' => 'platform']);
get_footer();
