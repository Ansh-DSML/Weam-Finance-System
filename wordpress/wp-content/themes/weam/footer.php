<?php
/**
 * FILE: wordpress/wp-content/themes/weam/footer.php
 * DOES: Closes <main>, prints the footer columns and calls wp_footer().
 * HOLDS: Footer navigation, legal links, the usage-counts choice banner (hidden until consent.js finds no choice) and the footer link that reopens it, the trademark / non-affiliation line (wording needs legal sign-off, see CLAIMS_REGISTER row 18),
 *       and the copyright line.
 */
defined('ABSPATH') || exit; ?>
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="site-footer__grid">
      <div><div class="brand">weam</div><p>Live financial intelligence for multi-location and franchise brands.</p></div>
      <div><strong>Platform</strong><br><a href="<?php echo esc_url(home_url('/platform/')); ?>">Command cards</a><br><a href="<?php echo esc_url(home_url('/integrations/')); ?>">Integrations</a></div>
      <div><strong>Solutions</strong><br><a href="<?php echo esc_url(home_url('/solutions/')); ?>">100 or fewer</a><br><a href="<?php echo esc_url(home_url('/solutions/?size=large')); ?>">Over 100</a></div>
      <div><strong>Company</strong><br><?php weam_render_menu('footer', '<br>'); ?></div>
    </div>
    <p class="site-footer__legal" data-legal="trademarks">Product names and logos are trademarks of their respective owners. Weam is not affiliated with or endorsed by them unless stated.</p>
    <small>&copy; <?php echo esc_html(gmdate('Y')); ?> Weam. All rights reserved.</small>
    <button type="button" class="linkbtn" data-consent-open>Privacy choices</button>
    <p class="sr-only" role="status" aria-live="polite" data-consent-status></p>
  </div>
</footer>
<section class="consent" data-weam-consent role="region" aria-labelledby="consent-h" hidden>
  <div class="consent__in">
    <div class="consent__text">
      <h2 id="consent-h">Your privacy choices</h2>
      <p>We would like to count which pages and buttons people use, so we can improve this site. The counts carry no name or email and are kept for 90 days. If you say no, the site works exactly the same. <a href="<?php echo esc_url(home_url('/privacy/')); ?>">Privacy notice</a></p>
    </div>
    <div class="consent__actions">
      <button type="button" class="consent__btn" data-consent-accept>Accept counts</button>
      <button type="button" class="consent__btn" data-consent-decline>Decline</button>
    </div>
  </div>
</section>
<?php wp_footer(); ?>
</body>
</html>
