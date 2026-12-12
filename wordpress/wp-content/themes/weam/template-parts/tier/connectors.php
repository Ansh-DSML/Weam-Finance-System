<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/connectors.php
 * DOES: "Connects to what you already run": the connector catalogue in 13 categories, each as a card of system names, plus the rule for closed and legacy systems.
 * HOLDS: Data from capabilities.json ('connectors'). Connectors are built per client need; the section says the list does not claim every system is live.
 */
defined('ABSPATH') || exit;
$cap = weam_cap();
?>
<section class="sec sec--white tier-conn" id="connectors"><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">Connectors</div><h2>Connects to what you already run.</h2></div>
    <p>Connectors are built per client need. This list does not claim every system is already live. See the <a class="text-link" href="<?php echo esc_url(home_url('/integrations/')); ?>">integrations page</a> for status.</p></div>
  <div class="conn">
    <?php foreach ($cap['connectors'] as $c) : $names = array_map('trim', preg_split('/,\s*(?![^()]*\))/', $c['systems']) ?: []);       // split on commas outside brackets ?>
    <article class="conncard" data-rise>
      <h3><?php echo esc_html($c['category']); ?></h3>
      <ul class="chips"><?php foreach ($names as $s) : ?><li><?php echo esc_html($s); ?></li><?php endforeach; ?></ul>
    </article>
    <?php endforeach; ?>
  </div>
  <div class="callout" data-rise>
    <h3>No API? No problem.</h3>
    <ul class="ticks">
      <li>Franchisees with no integration can send templated spreadsheets, email or SFTP files, which are parsed, validated and returned with rejection notes.</li>
      <li>Legacy and closed systems use file drops, scheduled exports or screen-level adapters, only through channels your contracts permit.</li>
      <li>A data-access registry records which franchise-agreement right permits which access, with scoped credentials and consent logs.</li>
    </ul>
  </div>
</div></section>
