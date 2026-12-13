<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-platform.php
 * DOES: Page template for /platform/ (labelled "Services" in the menu): the services, each with its own demo page or a Book a call link.
 * HOLDS: The same card section as the home page (so the two can never disagree), a short lead-in, and the closing pair of calls to action.
 */
/* Template Name: Services */
defined('ABSPATH') || exit;
$d = weam_page_data('platform');
get_header(); ?>
<section class="sec sec--white pp"><div class="wrap">
  <h1><?php echo esc_html($d['h1'] ?? get_the_title()); ?></h1>
  <p class="sec__lead"><?php echo esc_html($d['lede'] ?? ''); ?></p>
  <?php if (!empty($d['answer'])) : ?><p class="answer"><?php echo esc_html($d['answer']); ?></p><?php endif; ?>
</div></section>
<?php get_template_part('template-parts/section-command-cards'); ?>
<section class="sec sec--yellow"><div class="wrap pp__cta"><h2>Not sure where to start?</h2><p><?php weam_ctas('platform'); ?></p></div></section>
<?php get_footer();
