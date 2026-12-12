<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-solutions.php
 * DOES: Page template for /solutions/: who Weam is for at each scale (100 locations or fewer vs over 100).
 * HOLDS: A heading band, the two-tier switcher (default chosen by ?size=small|large), the side-by-side comparison table from weam_page_data('solutions'),
 *       and a closing CTA pair. Linked from the header, the footer and the home page's two-ways-in section.
 */
/* Template Name: Solutions by scale */
defined('ABSPATH') || exit;
$d = weam_page_data('solutions');
get_header();
get_template_part('template-parts/page-hero', null, [
    'crumbs' => [['Home', home_url('/')], ['Solutions by scale', '']], 'eyebrow' => 'Solutions by scale', 'h1' => (string) $d['h1'], 'lede' => (string) $d['lede'], 'answer' => (string) ($d['answer'] ?? ''),
    'aside' => ['title' => 'Two ways in', 'items' => [
        ['100 locations or fewer', 'Your full finance system, royalty engine included', '#scale'],
        ['Over 100 locations', 'An intelligence layer on top of the systems you run', '#scale'],
    ]],
]);
get_template_part('template-parts/section-two-tiers'); ?>
<section class="sec sec--white"><div class="wrap"><div class="sec__eyebrow">Side by side</div><div class="prose prose--wide"><?php weam_render_blocks($d['blocks']); ?></div></div></section>
<?php get_template_part('template-parts/section-close', null, ['h2' => 'Not sure which fits?', 'lede' => 'Tell us how many locations you run and which systems you use, and we will say which way in makes sense.', 'where' => 'solutions']);
get_footer();
