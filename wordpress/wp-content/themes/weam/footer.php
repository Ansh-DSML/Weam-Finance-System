<?php
/**
 * FILE: wordpress/wp-content/themes/weam/footer.php
 * DOES: Closes <main>, prints the footer columns and calls wp_footer().
 * HOLDS: Footer navigation, legal links, and the copyright line.
 */
defined('ABSPATH') || exit; ?>
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="site-footer__grid">
      <div><div class="brand">weam</div><p>Live financial intelligence for multi-location and franchise brands.</p></div>
      <div><strong>Platform</strong><br><a href="<?php echo esc_url(home_url('/platform/')); ?>">Command cards</a><br><a href="<?php echo esc_url(home_url('/integrations/')); ?>">Integrations</a></div>
      <div><strong>Solutions</strong><br><a href="<?php echo esc_url(home_url('/solutions/')); ?>">100 or fewer</a><br><a href="<?php echo esc_url(home_url('/solutions/')); ?>#over-100">Over 100</a></div>
      <div><strong>Company</strong><br><a href="<?php echo esc_url(home_url('/security/')); ?>">Security and audit</a><br><a href="<?php echo esc_url(home_url('/privacy/')); ?>">Privacy</a></div>
    </div>
    <small>&copy; <?php echo esc_html(gmdate('Y')); ?> Weam. All rights reserved.</small>
  </div>
</footer>
<?php wp_footer(); ?>
</body>
</html>
