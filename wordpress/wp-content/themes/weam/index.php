<?php
/**
 * FILE: wordpress/wp-content/themes/weam/index.php
 * DOES: Required fallback template; used only when no more specific template matches.
 * HOLDS: A basic loop.
 */
defined('ABSPATH') || exit; get_header(); ?>
<section class="sec sec--white"><div class="wrap">
<?php if (have_posts()) : while (have_posts()) : the_post(); ?>
  <article><h2><?php echo esc_html(get_the_title()); ?></h2><?php the_content(); ?></article>
<?php endwhile; endif; ?>
</div></section>
<?php get_footer();
