<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/hero-data.php
 * DOES: Holds the data behind the home hero: the seven tools that float in the before state and the three demo rows of the royalty match.
 * HOLDS: weam_hero_sources() (seven tools, each with its starting place on the stage; a logo is shown when the file exists, otherwise the name) and weam_hero_rows() (Unit 12 and Unit 77 balance,
 *       Unit 41 is the demo gap taken from weam_demo_match() so the hero and the claims register carry the same numbers). All figures are made up and labelled so on the page.
 */
defined('ABSPATH') || exit;

function weam_hero_sources(): array {
 // The seven tools the owner supplied logos for. They float on the stage and, on Connect, fly to its centre (50, 50), where the statement opens; the order sets the stagger.
 // x and y are percentages of the stage, scattered so no two logo boxes can touch (28 apart across or 16 apart down) and none sits on the edge; r is the tilt in degrees.
 return [
  ['slug'=>'servicetitan','name'=>'ServiceTitan','x'=>18,'y'=>14,'r'=>-6],
  ['slug'=>'quickbooks','name'=>'QuickBooks','x'=>58,'y'=>10,'r'=>4],
  ['slug'=>'xero','name'=>'Xero','x'=>82,'y'=>31,'r'=>7],
  ['slug'=>'sage-intacct','name'=>'Sage Intacct','x'=>36,'y'=>37,'r'=>-4],
  ['slug'=>'netsuite','name'=>'NetSuite','x'=>74,'y'=>58,'r'=>-5],
  ['slug'=>'housecall-pro','name'=>'Housecall Pro','x'=>17,'y'=>63,'r'=>5],
  ['slug'=>'jobber','name'=>'Jobber','x'=>46,'y'=>85,'r'=>-7],
 ];
}

/** Three units: reported by the franchisee, recorded in the job system, deposited at the bank. Unit 41 carries the gap. */
function weam_hero_rows(): array {
    $m = weam_demo_match();
    return [
        ['unit' => 'Unit 12', 'reported' => 92400, 'recorded' => 92400, 'deposits' => 92400, 'gap' => 0],
        ['unit' => 'Unit 41', 'reported' => $m['reported']['value'], 'recorded' => $m['recorded']['value'], 'deposits' => $m['deposits']['value'], 'gap' => $m['gap']],
        ['unit' => 'Unit 77', 'reported' => 148650, 'recorded' => 148650, 'deposits' => 148650, 'gap' => 0],
    ];
}
