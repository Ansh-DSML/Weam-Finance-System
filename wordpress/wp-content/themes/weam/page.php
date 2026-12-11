<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page.php
 * DOES: Default template for standard pages (privacy, security, long-form content).
 * HOLDS: Title plus the_content() inside the standard wrap.
 */
defined('ABSPATH') || exit; get_header(); ?>
<section class="sec sec--white"><div class="wrap">
<?php while (have_posts()) : the_post(); ?>
  <h1 style="font-size:clamp(36px,5vw,64px)"><?php the_title(); ?></h1>
  <div style="margin-top:24px;max-width:760px"><?php the_content(); ?></div>
<?php endwhile; ?>
</div></section>
<?php get_footer();
