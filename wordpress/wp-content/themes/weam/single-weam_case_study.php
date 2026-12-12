<?php
/**
 * FILE: wordpress/wp-content/themes/weam/single-weam_case_study.php
 * DOES: One customer story at /case-studies/<slug>/ (Task 9.1). Only reachable once the customer's written permission date is set (the plugin answers 404 otherwise).
 * HOLDS: Breadcrumb, customer name, headline result with its source, an approved quote (word for word), the story text and the two CTAs.
 */
defined('ABSPATH') || exit; get_header(); ?>
<?php while (have_posts()) : the_post(); $id = get_the_ID(); ?>
<section class="sec sec--white"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    <li><a href="<?php echo esc_url(get_post_type_archive_link('weam_case_study')); ?>">Case studies</a></li>
    <li><span aria-current="page"><?php echo esc_html(get_the_title()); ?></span></li>
  </ol></nav>
  <?php $who = (string) get_post_meta($id, '_weam_customer', true); if ($who !== '') : ?><div class="cs__who"><?php echo esc_html($who); ?></div><?php endif; ?>
  <h1 class="page-title"><?php echo esc_html(get_the_title()); ?></h1>
  <?php $res = (string) get_post_meta($id, '_weam_result', true); if ($res !== '') : ?><p class="sec__lead"><?php echo esc_html($res); ?></p><?php endif; ?>
  <?php $q = (string) get_post_meta($id, '_weam_quote', true); if ($q !== '') : $by = (string) get_post_meta($id, '_weam_quote_by', true); ?>
  <blockquote class="cs__quote"><p><?php echo esc_html($q); ?></p><?php if ($by !== '') : ?><footer><?php echo esc_html($by); ?></footer><?php endif; ?></blockquote>
  <?php endif; ?>
  <div class="prose page-block"><?php the_content(); ?></div>
</div></section>
<section class="sec sec--butter"><div class="wrap sec__center"><h2>See what Weam finds in your numbers</h2><p class="ctas"><?php weam_ctas('case-study'); ?></p></div></section>
<?php endwhile; get_footer();
