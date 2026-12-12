<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-pilot.php
 * DOES: Page template for /request-a-pilot/: pilot scope, what we need, timeline, then the pilot lead form.
 * HOLDS: Headline and text from weam_page_data('request-a-pilot') (no duration or price is promised) and get_template_part for
 *       template-parts/form-lead.php with kind=pilot.
 */
/* Template Name: Request a pilot */
defined('ABSPATH') || exit;
$d = weam_page_data('request-a-pilot');
get_header();
get_template_part('template-parts/page-hero', null, [
    'crumbs' => [['Home', home_url('/')], ['Request a pilot', '']], 'eyebrow' => 'Request a pilot', 'h1' => (string) $d['h1'], 'lede' => (string) $d['lede'], 'answer' => (string) ($d['answer'] ?? ''),
    'aside' => ['title' => 'What you get', 'items' => [
        ['Three to five locations', 'Connected read-only. Nothing is changed in your systems.', ''],
        ['Your history', 'Pulled in so there is something real to reconcile.', ''],
        ['A findings report', 'Your own variance report, ready to hand to your CFO.', ''],
    ]],
]);
get_template_part('template-parts/section-pilot-path', null, ['ctas' => false]); ?>
<section class="sec sec--blush"><div class="wrap split">
  <div class="split__copy">
    <div class="sec__eyebrow">Before you apply</div>
    <div class="prose page-block"><?php weam_render_blocks($d['blocks']); ?></div>
  </div>
  <div class="split__form" id="pilot-form">
    <div class="sec__eyebrow">Tell us about your brand</div>
    <h2 id="pilot-form-title" class="split__title">Request a pilot</h2>
    <?php get_template_part('template-parts/form-lead', null, ['kind' => 'pilot']); ?>
  </div>
</div></section>
<?php get_template_part('template-parts/section-faq');
get_footer();
