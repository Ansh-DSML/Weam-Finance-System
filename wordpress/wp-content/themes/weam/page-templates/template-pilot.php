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
get_header(); ?>
<section class="sec sec--white"><div class="wrap">
  <h1 class="page-title"><?php echo esc_html($d['h1']); ?></h1>
  <p class="sec__lead"><?php echo esc_html($d['lede']); ?></p>
  <?php if (!empty($d['answer'])) : ?><p class="answer"><?php echo esc_html($d['answer']); ?></p><?php endif; ?>
  <div class="prose page-block"><?php weam_render_blocks($d['blocks']); ?></div>
  <h2 id="pilot-form" class="page-block">Tell us about your brand</h2>
  <div class="page-block"><?php get_template_part('template-parts/form-lead', null, ['kind' => 'pilot']); ?></div>
</div></section>
<?php get_footer();
