<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/step-screen.php
 * DOES: Draws the computer screen shown beside each of the three steps in "Three moves. Nothing to rip out." (connect, match, assign), so each step has a chart that says what the step does.
 * HOLDS: One inline SVG per kind in $args['kind']: "connect" (five links filling up on a timeline, a Read-only tag), "match" (reported, recorded and deposited bars for three units, the one short bar
 *       topped with the missing piece in red), "assign" (three open exceptions each with a named owner, and an escalation timeline with a red dot). Shapes and short words only: no number,
 *       no percent, no money, no customer, so the drawing makes no claim (docs/CLAIMS_REGISTER.md row 43). Every text sits in its own space (measured, nothing overlaps or is cropped: the SVG is
 *       scaled whole, never sliced). The bars and timelines grow once when the screen is first seen (CSS in sections.css, only for visitors who allow motion).
 */
defined('ABSPATH') || exit;
$kind = (string) ($args['kind'] ?? '');
$label = ['connect' => 'A computer screen titled Connections: five of your tools linking up one by one on a timeline, each marked linked, with a Read-only tag.',
          'match'   => 'A computer screen titled Royalty match, on demo data: three bars for each of three units (reported, recorded and deposited). Two units have bars of equal height; one has a short reported bar with the missing piece in red and a Gap tag.',
          'assign'  => 'A computer screen titled Exceptions: three open gaps, each with a named owner, above an escalation timeline that ends in a red dot.'][$kind] ?? '';
if ($label === '') { return; }
$title = ['connect' => 'Connections', 'match' => 'Royalty match', 'assign' => 'Exceptions'][$kind];
?>
<svg class="art art--screen" viewBox="0 0 640 420" role="img" aria-label="<?php echo esc_attr($label); ?>" preserveAspectRatio="xMidYMid meet">
  <rect class="art-stand" x="292" y="366" width="56" height="28"/><rect class="art-stand" x="226" y="390" width="188" height="14" rx="7"/>
  <rect class="art-frame" x="20" y="8" width="600" height="362" rx="18"/>
  <rect class="art-glass" x="34" y="22" width="572" height="334" rx="9"/>
  <circle class="art-red" cx="56" cy="42" r="6"/><circle class="art-yellow" cx="76" cy="42" r="6"/><circle class="art-blue" cx="96" cy="42" r="6"/>
  <text class="art-text art-h" x="122" y="49"><?php echo esc_html($title); ?></text>
<?php if ($kind === 'connect') : ?>
  <rect class="art-yellow" x="470" y="26" width="118" height="32" rx="16"/><text class="art-text art-s art-b" x="529" y="48" text-anchor="middle">Read-only</text>
  <g class="scr-rows">
  <?php foreach ([['Accounting', 100, 'Linked'], ['Job system', 100, 'Linked'], ['CRM', 100, 'Linked'], ['Payroll', 100, 'Linked'], ['Bank feed', 62, 'Linking']] as $i => [$name, $pct, $state]) : $y = 72 + $i * 48; ?>
    <g>
      <rect class="art-card" x="50" y="<?php echo (int) $y; ?>" width="540" height="40" rx="9"/>
      <circle class="<?php echo esc_attr($pct === 100 ? 'art-yellow' : 'art-blue'); ?>" cx="74" cy="<?php echo (int) ($y + 20); ?>" r="7"/>
      <text class="art-text art-s art-b" x="94" y="<?php echo (int) ($y + 26); ?>"><?php echo esc_html($name); ?></text>
      <rect class="art-blue" x="226" y="<?php echo (int) ($y + 14); ?>" width="220" height="12" rx="6"/>
      <rect class="art-yellow art-run" x="226" y="<?php echo (int) ($y + 14); ?>" width="<?php echo (int) round(220 * $pct / 100); ?>" height="12" rx="6"/>
      <text class="art-text art-s" x="572" y="<?php echo (int) ($y + 26); ?>" text-anchor="end"><?php echo esc_html($state); ?></text>
    </g>
  <?php endforeach; ?>
  </g>
  <text class="art-muted" x="52" y="336">Nothing is replaced. Nothing is written back.</text>
<?php elseif ($kind === 'match') : ?>
  <rect class="art-yellow" x="476" y="26" width="112" height="32" rx="16"/><text class="art-text art-s art-b" x="532" y="48" text-anchor="middle">Demo data</text>
  <?php foreach ([['art-blue', 'Reported', 52], ['art-yellow', 'Recorded', 172], ['art-ink', 'Deposited', 292]] as [$cls, $name, $x]) : ?>
    <rect class="<?php echo esc_attr($cls); ?>" x="<?php echo (int) $x; ?>" y="78" width="14" height="14" rx="3"/><text class="art-muted" x="<?php echo (int) ($x + 22); ?>" y="90"><?php echo esc_html($name); ?></text>
  <?php endforeach; ?>
  <g aria-hidden="true"><line class="art-line" x1="52" x2="588" y1="296" y2="296"/><line class="art-line art-dash" x1="52" x2="588" y1="244" y2="244"/><line class="art-line art-dash" x1="52" x2="588" y1="192" y2="192"/><line class="art-line art-dash" x1="52" x2="588" y1="140" y2="140"/></g>
  <g class="scr-bars">
  <?php foreach ([['Unit 12', 160, [120, 120, 120]], ['Unit 41', 320, [78, 132, 132]], ['Unit 77', 480, [96, 96, 96]]] as [$unit, $cx, $hs]) :
      foreach ($hs as $k => $h) : $x = $cx - 61 + $k * 44; $cls = ['art-blue', 'art-yellow', 'art-ink'][$k]; ?>
    <rect class="<?php echo esc_attr($cls . ' art-grow'); ?>" x="<?php echo (int) $x; ?>" y="<?php echo (int) (296 - $h); ?>" width="34" height="<?php echo (int) $h; ?>" rx="4"/>
  <?php endforeach; endforeach; ?>
  </g>
  <rect class="art-red art-dash art-pop" x="259" y="164" width="34" height="54" rx="4"/>
  <rect class="art-reddeep art-pop" x="288" y="116" width="64" height="28" rx="14"/><text class="art-text art-s art-b art-on-ink art-pop" x="320" y="136" text-anchor="middle">Gap</text>
  <?php foreach ([['Unit 12', 160], ['Unit 41', 320], ['Unit 77', 480]] as [$unit, $cx]) : ?>
    <text class="art-text art-s" x="<?php echo (int) $cx; ?>" y="322" text-anchor="middle"><?php echo esc_html($unit); ?></text>
  <?php endforeach; ?>
<?php elseif ($kind === 'assign') : ?>
  <rect class="art-yellow" x="438" y="26" width="150" height="32" rx="16"/><text class="art-text art-s art-b" x="513" y="48" text-anchor="middle">Owner named</text>
  <g class="scr-rows">
  <?php foreach ([['Unit 41', 'Reported below recorded', 'Finance lead'], ['Unit 12', 'Deposit not at the bank', 'Data lead'], ['Unit 77', 'Fee billed twice', 'Finance lead']] as $i => [$unit, $why, $who]) : $y = 74 + $i * 52; ?>
    <g>
      <rect class="art-card" x="50" y="<?php echo (int) $y; ?>" width="540" height="44" rx="9"/>
      <circle class="art-red" cx="74" cy="<?php echo (int) ($y + 22); ?>" r="8"/>
      <text class="art-text art-s art-b" x="96" y="<?php echo (int) ($y + 28); ?>"><?php echo esc_html($unit); ?></text>
      <text class="art-text art-s" x="176" y="<?php echo (int) ($y + 28); ?>"><?php echo esc_html($why); ?></text>
      <rect class="art-blue" x="438" y="<?php echo (int) ($y + 8); ?>" width="140" height="28" rx="14"/><text class="art-text art-s" x="508" y="<?php echo (int) ($y + 28); ?>" text-anchor="middle"><?php echo esc_html($who); ?></text>
    </g>
  <?php endforeach; ?>
  </g>
  <text class="art-muted" x="52" y="262">Escalation clock</text>
  <rect class="art-blue" x="52" y="274" width="536" height="14" rx="7"/>
  <rect class="art-yellow art-run" x="52" y="274" width="376" height="14" rx="7"/>
  <circle class="art-ring-red" cx="470" cy="281" r="16"/><circle class="art-red art-pop" cx="470" cy="281" r="9"/>
  <text class="art-text art-s" x="52" y="322">Assigned</text><text class="art-text art-s" x="470" y="322" text-anchor="middle">Escalates</text>
<?php endif; ?>
</svg>
