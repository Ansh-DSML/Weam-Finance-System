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
get_header(); ?>
<section class="sec sec--white sec--flush"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    <li><span aria-current="page">Solutions by scale</span></li>
  </ol></nav>
  <div class="sec__eyebrow">Solutions by scale</div>
  <h1 class="page-title"><?php echo esc_html($d['h1']); ?></h1>
  <p class="sec__lead"><?php echo esc_html($d['lede']); ?></p>
  <?php if (!empty($d['answer'])) : ?><p class="answer"><?php echo esc_html($d['answer']); ?></p><?php endif; ?>
</div></section>
<?php get_template_part('template-parts/section-two-tiers'); ?>
<section class="sec sec--blush"><div class="wrap"><div class="prose"><?php weam_render_blocks($d['blocks']); ?></div></div></section>
<section class="sec sec--butter"><div class="wrap sec__center"><h2>Not sure which fits?</h2><p class="ctas"><?php weam_ctas('solutions'); ?></p></div></section>
<?php get_footer();
