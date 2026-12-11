<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-book-call.php
 * DOES: Page template for /book-a-call/: short pitch plus the book-call lead form.
 * HOLDS: Template header comment, headline, and get_template_part for template-parts/form-
 *       lead.php with kind=book-call.
 */
/* Template Name: Book a call */
defined('ABSPATH') || exit;
get_header(); ?>
<section class="sec sec--white"><div class="wrap">
  <h1 style="font-size:clamp(36px,5vw,64px)">Book a call</h1>
  <p class="sec__lead">Tell us about your brand and we will confirm the next step.</p>
  <div style="margin-top:32px"><?php get_template_part('template-parts/form-lead', null, ['kind' => 'book-call']); ?></div>
</div></section>
<?php get_footer();
