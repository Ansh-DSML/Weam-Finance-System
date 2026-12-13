<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-solutions.php
 * DOES: Page template for /solutions/: the hub that sends each visitor to the plan for their size (100 locations or fewer, or over 100).
 * HOLDS: A heading band, the two separate plan cards (section-paths.php; never a comparison table), a short note on what both share, and a closing CTA pair.
 *       The two plan pages are children of this page: /solutions/up-to-100-locations/ and /solutions/over-100-locations/ (template-audience.php).
 */
/* Template Name: Solutions by scale */
defined('ABSPATH') || exit;
$d = weam_page_data('solutions');
get_header(); ?>
<section class="sec sec--white sec--flush"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    <li><span aria-current="page">Plans by size</span></li>
  </ol></nav>
  <h1 class="page-title"><?php echo esc_html($d['h1']); ?></h1>
  <p class="sec__lead"><?php echo esc_html($d['lede']); ?></p>
  <?php if (!empty($d['answer'])) : ?><p class="answer"><?php echo esc_html($d['answer']); ?></p><?php endif; ?>
</div></section>
<?php get_template_part('template-parts/section-paths'); ?>
<section class="sec sec--white"><div class="wrap"><div class="prose"><?php weam_render_blocks($d['blocks']); ?></div></div></section>
<section class="sec sec--yellow"><div class="wrap sec__center"><h2>Not sure which fits?</h2><p class="ctas"><?php weam_ctas('solutions'); ?></p></div></section>
<?php get_footer();
