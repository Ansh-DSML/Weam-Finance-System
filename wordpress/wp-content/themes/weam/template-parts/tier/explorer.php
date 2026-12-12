<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/explorer.php
 * DOES: The full feature list for the tier: a module index on the left, then every module as a collapsible panel with its features (id, name, what it does, how it is delivered).
 * HOLDS: Search box, delivery filter chips and "expand all" (tier.js; live count in an aria-live line). Every feature is real markup, so search engines and no-script visitors get the whole list
 *       (each module is a <details>). The first module starts open.
 */
defined('ABSPATH') || exit;
$tier = $args['tier']; $t = $args['data'];
$kinds = array_filter(['Native' => $t['native'], 'Native + Overlay' => $t['both'], 'Overlay' => $t['overlay']]);
?>
<section class="sec sec--blush tier-explorer" id="features" data-explorer><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">Every feature</div><h2>The complete list, module by module.</h2></div>
    <p>A working-draft capability list, not a price list or a commitment. Some items depend on each brand's contracts and systems.</p></div>
  <div class="xp-tools" role="search">
    <label class="xp-search"><span class="sr-only">Search features</span>
      <svg viewBox="0 0 24 24" aria-hidden="true" width="18" height="18"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l5 5"/></svg>
      <input type="search" data-xp-q placeholder="Search features, for example ACH, nexus, chart of accounts" autocomplete="off" maxlength="80"></label>
    <?php if (count($kinds) > 1) : ?>
    <div class="xp-chips" role="group" aria-label="Filter by how a feature is delivered">
      <button type="button" class="chip-btn" data-xp-kind="" aria-pressed="true">All <b><?php echo (int) $t['total']; ?></b></button>
      <?php foreach ($kinds as $k => $n) : ?><button type="button" class="chip-btn" data-xp-kind="<?php echo esc_attr($k); ?>" aria-pressed="false"><?php echo esc_html($k); ?> <b><?php echo (int) $n; ?></b></button><?php endforeach; ?>
    </div>
    <?php endif; ?>
    <button type="button" class="xp-toggle" data-xp-all hidden>Expand all</button>
  </div>
  <p class="xp-status" role="status" aria-live="polite" data-xp-status>Showing all <?php echo (int) $t['total']; ?> features.</p>
  <div class="xp">
    <nav class="xp-index" aria-label="Modules" data-xp-index>
      <ol><?php foreach ($t['modules'] as $m) : ?>
        <li><a href="#<?php echo esc_attr($m['slug']); ?>" data-xp-link="<?php echo esc_attr($m['slug']); ?>"><i><?php echo str_pad((string) $m['n'], 2, '0', STR_PAD_LEFT); ?></i><span><?php echo esc_html($m['short']); ?></span><em data-xp-n="<?php echo esc_attr($m['slug']); ?>"><?php echo count($m['features']); ?></em></a></li>
      <?php endforeach; ?></ol>
    </nav>
    <div class="xp-list">
      <?php foreach ($t['modules'] as $i => $m) : ?>
      <details class="mod" id="<?php echo esc_attr($m['slug']); ?>" data-mod<?php echo $i === 0 ? ' open' : ''; ?>>
        <summary><span class="mod__n"><?php echo str_pad((string) $m['n'], 2, '0', STR_PAD_LEFT); ?></span>
          <span class="mod__t"><b><?php echo esc_html($m['title']); ?></b><small><?php echo esc_html($m['group']); ?></small></span>
          <span class="mod__c"><i data-mod-n><?php echo count($m['features']); ?></i> features</span><span class="mod__x" aria-hidden="true"></span></summary>
        <div class="mod__body">
          <p class="mod__intro"><?php echo esc_html($m['intro']); ?></p>
          <?php if ($m['note'] !== '') : ?><p class="mod__note"><b>In this tier:</b> <?php echo esc_html($m['note']); ?></p><?php endif; ?>
          <ul class="feat">
            <?php foreach ($m['features'] as $f) :
              $kind = $f['delivery'] === 'Native' ? 'native' : ($f['delivery'] === 'Overlay' ? 'overlay' : 'both'); ?>
            <li class="feat__row" data-kind="<?php echo esc_attr($f['delivery']); ?>" data-text="<?php echo esc_attr(strtolower($f['id'] . ' ' . $f['name'] . ' ' . $f['desc'])); ?>">
              <span class="feat__id"><?php echo esc_html($f['id']); ?></span>
              <div class="feat__main"><b><?php echo esc_html($f['name']); ?></b><p><?php echo esc_html($f['desc']); ?></p></div>
              <span class="badge badge--<?php echo $kind; ?>"><?php echo esc_html($f['delivery']); ?></span>
            </li>
            <?php endforeach; ?>
          </ul>
        </div>
      </details>
      <?php endforeach; ?>
      <p class="xp-empty" data-xp-empty hidden>No feature matches that search. Try a shorter word, or clear the filter.</p>
    </div>
  </div>
  <?php if ($t['exclusive']) : ?>
  <div class="onlyhere" data-rise>
    <h3>Only in this tier</h3>
    <p><?php echo $tier === 'over-100' ? 'These belong to the overlay path and are not part of the 100 or fewer offer:' : 'These stay in your own system on the over 100 path, so they are part of this tier only:'; ?></p>
    <ul><?php foreach ($t['exclusive'] as $e) : ?><li><i><?php echo esc_html($e['id']); ?></i> <?php echo esc_html($e['name']); ?></li><?php endforeach; ?></ul>
  </div>
  <?php endif; ?>
</div></section>
