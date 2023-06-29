This mod adds a total of 16 [weather types](https://starbounder.org/Weather).

## Weather Types

- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_ionic_drizzle.png) [[Ionic Drizzle|Weather#Ionic Drizzle]]
- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_ionic_rain.png) [[Ionic Rain|Weather#Ionic Rain]]
- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_ionic_storm.png) [[Ionic Storm|Weather#Ionic Storm]]
- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_ionic_peak.png) [[Ionic Peak|Weather#Ionic Peak]]
- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_glow_rain.png) [[Glowing Rain|Weather#Glowing Rain]]
- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_crystal_fall.png) [[Crystal Fall|Weather#Crystal Fall]]
- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_stardust_fall.png) [[Stardust Fall|Weather#Stardust Fall]]
- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_stardust_storm.png) [[Stardust Storm|Weather#Stardust Storm]]
- ![ ](https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_orbital_strike.png) [[Orbital Strike|Weather#Orbital Strike]]
- [[Sleeping Fog|Weather#Sleeping Fog]]
- [[Enternia Meteors|Weather#Enternia Meteors]]
- [[Enternia Cyclone|Weather#Enternia Cyclone]]
- [[Dreamer's Fallout|Weather#Dreamer's Fallout]]
- [[Starfall|Weather#Starfall]]
- [[Ionic Heat|Weather#Ionic Heat]]


### Weather Config
Weather configs are possible weather sets that a planet can have, with their own chances of happening.

All weather configs can be found in [/weather.config.patch](https://github.com/Ceterai/Enternia/blob/main/weather.config.patch).  
Additionally, you can see a list of weather configs for each planet added by this mod on [[their respective pages|Planets]].

### Weather List

#### Helpful

##### Glowing Rain

| Icon | Description | Planets | ID |
|:-:|-|:-:|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_glow_rain.png" width="32" height="32"/> | This sparkling rainfall lights up the sky and land to show the way in the dark!.. ..why are you looking up? ..oh. Beautiful! | <a href="Alterash"><img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/bookmarks/icons/ct_alterash_planet.png" width="32" height="32"/></a> <a href="Alterash Prime"><img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/bookmarks/icons/ct_alterash_prime_planet.png" width="32" height="32"/></a> | `ct_glow_rain`

##### Stardust Fall

| Icon | Description | Planets | ID |
|:-:|-|:-:|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_stardust_fall.png" width="32" height="32"/> | A happy colorful snowfall! Except instead of snow it's tiny specs of [[stardust]]. Watching them drift and slowly land on your face fills you with determination. | <a href="Alterash"><img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/bookmarks/icons/ct_alterash_planet.png" width="32" height="32"/></a> | `ct_stardust_fall`

##### Starfall

| Icon | Description | Planets | ID |
|:-:|-|:-:|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_starfall.png" width="32" height="32"/> | You see beautiful stars fall gracefully from the sky! Standing under this starfall while making a wish fills you with determination. And once star falls from the sky it leaves [[stardust]] shards everywhere... That's why [[Alterash Gardens]] are always covered with these colorful crystals. | <a href="Alterash"><img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/bookmarks/icons/ct_alterash_planet.png" width="32" height="32"/></a> | `ct_starfall`

#### Neutral

##### Ionic Drizzle

| Icon | Description | Planets | ID |
|:-:|-|:-:|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_ionic_drizzle.png" width="32" height="32"/> | Just a little drizzle with a little zap to it. Mostly harmless. | <a href="Alterash"><img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/bookmarks/icons/ct_alterash_planet.png" width="32" height="32"/></a> <a href="Alterash Prime"><img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/bookmarks/icons/ct_alterash_prime_planet.png" width="32" height="32"/></a> | `ct_ionic_drizzle`

#### Dangerous

##### Ionic Rain

ID: `ct_ionic_rain`

| Icon | Description | Planets |
|-|-|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_ionic_rain.png" width="32" height="32"/> | The ionized droples fall onto you, applying [Ionic Shock](Status-Effects#Ionic-Shock). Be careful! | [[Alterash]], [[Alterash Prime]] |

##### Meteostasis

ID: `ct_meteostasis`

| Icon | Description | Planets |
|-|-|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_meteostasis.png" width="32" height="32"/> | You feel slightly dry, even though it's not that hot outside. Applies [Ionic Stroke](Status-Effects#Ionic-Stroke). | [[Alterash]], [[Alterash Prime]] |

##### Crystal Fall

ID: `ct_crystal_fall`

| Icon | Description | Planets |
|-|-|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_crystal_fall.png" width="32" height="32"/> | Crystals are falling from the sky! Some say it's [[stardust]] crystals, desaturated by the ionic atmosphere of the planet. These crystals deal damage and apply [Ionic Stun](Status-Effects#Ionic-Stun). Be careful! | [[Alterash Prime]] |

##### Stardust Storm

ID: `ct_stardust_storm`

| Icon | Description | Planets |
|-|-|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_stardust_storm.png" width="32" height="32"/> | [[Stardust]] crystals are falling from the sky! These crystals are small, but are hard to avoid and deal damage on impact. Be careful! | [[Alterash]] |

#### Deadly

##### Ionic Storm

ID: `ct_ionic_storm`

| Icon | Description | Planets |
|-|-|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_ionic_storm.png" width="32" height="32"/> | Electrified water is pouring from the sky! Applies [Ionic Shock](Status-Effects#Ionic-Shock) while quickly raising the water levels. Has a chance of lightning. | [[Alterash]], [[Alterash Prime]] |

##### Ionic Peak

ID: `ct_ionic_peak`

| Icon | Description | Planets |
|-|-|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_ionic_peak.png" width="32" height="32"/> | You feel very nauseous. Millions of invisible ionic specs travel through your body, applying [Ionic Stroke](Status-Effects#Ionic-Stroke). | [[Alterash]], [[Alterash Prime]] |

##### Orbital Strike

ID: `ct_orbital_strike`

| Icon | Description | Planets |
|-|-|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_orbital_strike.png" width="32" height="32"/> | If you can hear the siren, run to the nearest shelter! A massive airstrike is incoming, and will cover the surface in deadly missiles! This is not a drill!! |

##### Dreamer's Fallout

ID: `ct_dreamers_fallout`

| Icon | Description | Planets |
|-|-|-|
| <img src="https://raw.githubusercontent.com/Ceterai/Enternia/main/interface/cockpit/weather/ct_dreamers_fallout.png" width="32" height="32"/> | A very rare and spectacular yet deadly weather event that occures on some [[enterash]] planets. Due to its rarity, not much is known about it, and it's always hard to determine if a specific planet is capable of producing such event in the first place. |
