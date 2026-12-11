<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-pilot.php
 * DOES: Page template for /request-a-pilot/: pilot scope plus the pilot lead form.
 * HOLDS: Template header comment, headline, and get_template_part for template-parts/form-
 *       lead.php with kind=pilot.
 */
/* Template Name: Request a pilot */
defined('ABSPATH') || exit;
get_header(); ?>
<section class="sec sec--white"><div class="wrap">
  <h1 style="font-size:clamp(36px,5vw,64px)">Request a pilot</h1>
  <p class="sec__lead">Three to five locations, read-only, with your real variance report at the end.</p>
  <div style="margin-top:32px"><?php get_template_part('template-parts/form-lead', null, ['kind' => 'pilot']); ?></div>
</div></section>
<?php get_footer();
