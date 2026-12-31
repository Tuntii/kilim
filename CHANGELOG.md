# Changelog

## [0.36.0](https://github.com/Tuntii/kilim/compare/v0.35.0...v0.36.0) (2026-12-31)

### Features

* **layout:** a grid container ([0762a1b](https://github.com/Tuntii/kilim/commit/0762a1ba4ec6bf636c04436209f98e8418b6937a))
* **layout:** a stack container ([23abc9f](https://github.com/Tuntii/kilim/commit/23abc9f0d0b0588fb021e4e69d7906ef0db28e68))
* **spinner:** a sign that something is going on ([afe1d1e](https://github.com/Tuntii/kilim/commit/afe1d1e22093de83d7f047c286f57e4e52c33172))

### Bug Fixes

* **image:** a PNG has at most 64 million pixels ([3c1f9ec](https://github.com/Tuntii/kilim/commit/3c1f9ec796082e665a74cc165c2be68f548d8d8c))
* **image:** cap PNG pixel count and validate IHDR fields ([8caccb7](https://github.com/Tuntii/kilim/commit/8caccb77bdf9a04cbd1fad28b42c3bf51898b9b9))
* **spinner:** finding its window does not bring the window libraries along ([e56bcad](https://github.com/Tuntii/kilim/commit/e56bcad04e81193e0e558e373dab52067881d3a2))

## [0.35.0](https://github.com/Tuntii/kilim/compare/v0.34.0...v0.35.0) (2026-12-30)

### Features

* **text:** what an input method composes is drawn in the text, not over it ([aa95f0e](https://github.com/Tuntii/kilim/commit/aa95f0e694b6e74ec6191ddf41a9423dd5664454))

### Bug Fixes

* a password field keeps its dead keys, without an input method ([3ac8678](https://github.com/Tuntii/kilim/commit/3ac86786acc241832833ca4e0ef96dc585e652c1))
* **browser:** enforce web_address? inside browse ([32961b1](https://github.com/Tuntii/kilim/commit/32961b16767ba373261031364e89d8ad83096ce2))
* **bug_server:** a full limiter makes room for new senders ([2d7d4aa](https://github.com/Tuntii/kilim/commit/2d7d4aa526d3dcfddefde66a9ce23e5cc481da56))
* **bug_server:** throttle Basic Auth failures, validate X-Real-IP, and avoid per-request limiter scans ([bb7ffbd](https://github.com/Tuntii/kilim/commit/bb7ffbd155391ec1b4f40a18090feb583aa7798d))
* **ci:** validate docs tarball before extraction and verify iyi installer checksums ([c4303ec](https://github.com/Tuntii/kilim/commit/c4303ec6e4f79b4e0d01cb0f9a7ab7c7153d4edc))
* **examples:** the whole package compiles on every system ([ae81f27](https://github.com/Tuntii/kilim/commit/ae81f2730e9b1f75e50b3bcb345e1be363f7c75b))
* **image:** a picture too large to hold is refused before any work ([5089a08](https://github.com/Tuntii/kilim/commit/5089a086b7798b7ccab6006ab00ae806fb0e5ad6))
* **image:** avoid Int32 overflow in buffer size calculations ([9761c03](https://github.com/Tuntii/kilim/commit/9761c03d8b356baca000be1de39002ac176216d2))
* **ime:** disable IME composition in secret fields on X11 and macOS ([63f2020](https://github.com/Tuntii/kilim/commit/63f2020056eed73602b0cc784353c55691e137e4))
* **macos:** an app's own window class may live in a module ([b070eb1](https://github.com/Tuntii/kilim/commit/b070eb1176234cf619dede84a68e4b3490f2473c))
* **macos:** avoid Int32 overflow in CgCanvas[#resize](https://github.com/Tuntii/kilim/issues/resize) ([78da5bd](https://github.com/Tuntii/kilim/commit/78da5bdb0436e030ee61340ad27a397ebfc5d342))
* **report:** ignore word-internal apostrophes when closing quotes ([17c702b](https://github.com/Tuntii/kilim/commit/17c702b29792f6dba928df02e672b0e117b1d36f))
* **report:** no word of the sheet stays in a report, whatever quotes it holds ([5be9627](https://github.com/Tuntii/kilim/commit/5be9627daa474f507ef5b2716552d21296d25706))
* tighten bounds checks in JPEG, Win32 IME, and D-Bus reader ([427b2bf](https://github.com/Tuntii/kilim/commit/427b2bf20ac550f5e7fc052fd446c19d0e4dd7f4))
* **x11:** poll, read and write are declared on macOS as iyi's library has them ([3619cec](https://github.com/Tuntii/kilim/commit/3619cecb8d2ec3df3f1bb78b7412d706b0a17867))
* **x11:** stop read_ready when read returns an error ([76959a0](https://github.com/Tuntii/kilim/commit/76959a02738ebcba6dd3be024e5ba14470da36ec))

## [0.34.0](https://github.com/Tuntii/kilim/compare/v0.33.0...v0.34.0) (2026-12-30)

### Features

* a row and a column can align their children across their direction ([d0c117a](https://github.com/Tuntii/kilim/commit/d0c117a2f23356af3951390ad38239f64ddf40fa))
* **search-field:** a text field with a cross that empties it ([706bd4e](https://github.com/Tuntii/kilim/commit/706bd4e7e0b7a7da05982d27294272a49acae3d7))
* smallest and largest sizes for every widget ([d6f2eb4](https://github.com/Tuntii/kilim/commit/d6f2eb44f1d560ce78323fa1e9dbc812b455318f))
* **table:** columns the user can resize ([6b36848](https://github.com/Tuntii/kilim/commit/6b36848df04e94800a02046c1e0872d4b7a3cc25))
* **table:** filter=, for a search above it ([93ec15f](https://github.com/Tuntii/kilim/commit/93ec15f4fd976e9910c5b5342209208e07dc25a4))
* **table:** on_resize and weights, to keep the columns' widths ([e0b9778](https://github.com/Tuntii/kilim/commit/e0b9778e25b1bd387a690baed01088a4c22a36e8))

### Bug Fixes

* **css:** a sheet of many variables is checked in good time ([e708ebd](https://github.com/Tuntii/kilim/commit/e708ebdd2f98ef3b40a5ddfddab0051d9a16107e))
* **css:** long selectors count toward what a sheet's nested rules may hold ([fa99dda](https://github.com/Tuntii/kilim/commit/fa99ddaeb3266943d4c355b3f07d1fceeff510dd))
* **docs:** the changelog page shows commit text as text ([47b243c](https://github.com/Tuntii/kilim/commit/47b243c3e72d37e314796eed9fc960af261efcaf))
* **docs:** the site's receiver takes files and folders only ([58d74d6](https://github.com/Tuntii/kilim/commit/58d74d6a521399e0bbce6c0eb96b7f136ba1d934))
* **file-dialog:** a suggested name picks no folder ([1efd992](https://github.com/Tuntii/kilim/commit/1efd992dfa3824ad0df1e1bd433b2ccf51765a6b))
* **image:** a picture with a very long side can be scaled ([0102c80](https://github.com/Tuntii/kilim/commit/0102c801468fd582833df2964e0d751b831bdd15))
* **image:** a PNG is read for its pixels alone, and only if it can hold them ([9c2fb17](https://github.com/Tuntii/kilim/commit/9c2fb172d80337fa11e1438b180f9fbbec01091b))
* **linux:** a limit to how deep values from the bus stand in each other ([bff53de](https://github.com/Tuntii/kilim/commit/bff53deffac8433a1bd5b0771b2628e8b251d49a))
* **linux:** many messages from the bus at once do not hold up the window ([18f6eec](https://github.com/Tuntii/kilim/commit/18f6eec52f8d6def35c4655e137d1efee97fe4e5))
* **report:** a message that fits no template goes without its words ([21b8bb5](https://github.com/Tuntii/kilim/commit/21b8bb5c32ca993823ead73c639979fd5546afd1))
* **search-field:** a held Escape does one thing, and a cross not drawn yet is not pressed ([ec856fa](https://github.com/Tuntii/kilim/commit/ec856faee44573f246bc333ef3f5955994938cbe))
* **table:** a filter begins at its first row and finds what the row shows ([4f2f3c8](https://github.com/Tuntii/kilim/commit/4f2f3c82c7e39efa5dd4fdcac28f8d3387cadabe))
* **table:** an edge that is not there has no height, whatever its least width ([e414e34](https://github.com/Tuntii/kilim/commit/e414e34bb92c065ec0bf1b4d09438f5bf73a2c7d))
* **table:** resizing keeps the focus, hidden columns stay hidden, and a narrow one is not widened ([4b79251](https://github.com/Tuntii/kilim/commit/4b79251c4ea999221311eddaf8f46c0ff9268b3e))
* **table:** widths changed by a drag the system ended are told, too ([5451b42](https://github.com/Tuntii/kilim/commit/5451b4265814680ca140574c210855ec6063265a))
* **text:** a long word without spaces is stepped through in good time in any script ([455cec9](https://github.com/Tuntii/kilim/commit/455cec9014a4c9bf43bc802d1f42addf58f921cd))
* **win32:** pasting stops at the end of the clipboard's memory ([e14e80e](https://github.com/Tuntii/kilim/commit/e14e80eaf20f5ca48402dca2d26a52286dcdae93))
* **x11:** a line break in a file's name does not make it two files ([281222a](https://github.com/Tuntii/kilim/commit/281222a7e630785814ea5ed9a351b65b9f8f34b0))
* **x11:** a paste ends after ten seconds, whatever the owner sends ([63a9cbb](https://github.com/Tuntii/kilim/commit/63a9cbb29f4bfa34e0e7f60079d793c1d22e7fdb))
* **x11:** an odd request for the clipboard neither ends the app nor takes its keys ([6708883](https://github.com/Tuntii/kilim/commit/6708883d40062141352297fd39b5a695c737038e))

### Performance

* a widget without a size limit pays one flag for it ([96b686e](https://github.com/Tuntii/kilim/commit/96b686eb41e634f01c9f24f0164b27c391ca14dc))

## [0.33.0](https://github.com/Tuntii/kilim/compare/v0.32.0...v0.33.0) (2026-12-29)

### Features

* **x11:** characters the typeface lacks come from the system's fonts ([779d02d](https://github.com/Tuntii/kilim/commit/779d02de6b1cf74914ab4fd583eb6fb3518bfd59))
* **x11:** emoji come from the emoji font ([651126d](https://github.com/Tuntii/kilim/commit/651126d912610834403d26a90a2d69ff16fb449a))
* **x11:** what an input method composes is drawn in the field ([9c4605f](https://github.com/Tuntii/kilim/commit/9c4605f197e308272e5c99c9cb2f5e08726ef43f))

### Bug Fixes

* **win:** a caret far away does not end the app ([8f5e6f8](https://github.com/Tuntii/kilim/commit/8f5e6f8ef884052fddb8db3e0e0a52a7971b837b))
* **x11:** a commit ends the composition, and a dropped one is reset, not made anew ([13f7f03](https://github.com/Tuntii/kilim/commit/13f7f038ff173e505425db8d3e8e270717582c3e))
* **x11:** a committed text does not stay drawn as composed, and the candidates follow a moved window ([0ca3deb](https://github.com/Tuntii/kilim/commit/0ca3deb27a39894f8e6ca2f58e4a10395b6b9a57))
* **x11:** a notch is not lost as the pointer comes in ([9338e6f](https://github.com/Tuntii/kilim/commit/9338e6f05368edec848c12e68829556af51804f2))
* **x11:** a sign beside a number stays next to its word from right to left ([c123957](https://github.com/Tuntii/kilim/commit/c1239578886a3ad3572f2728748bc4ea65e52a29))
* **x11:** brackets and spaces in a line from right to left go its way ([4d7b688](https://github.com/Tuntii/kilim/commit/4d7b688a2da7db2a93726e4208163a78b6b3a604))
* **x11:** composed text is not lost after an Enter, and a hung input method does not stop the window ([997d5dd](https://github.com/Tuntii/kilim/commit/997d5dda16998d7ce97d2a648649759f342e288e))
* **x11:** Escape and Backspace end a composition that ibus says nothing of ([80154c4](https://github.com/Tuntii/kilim/commit/80154c49f76919338f437d3c8da8a3736df2a069))
* **x11:** the caret's place is told once the last key has come back ([1a8a086](https://github.com/Tuntii/kilim/commit/1a8a086d71908b59f633def40983ba0120283764))
* **x11:** the composed text is counted in characters, and its two checks run ([5d59b1c](https://github.com/Tuntii/kilim/commit/5d59b1cb3855787cb6d118227c57541ea69c5c02))
* **x11:** the composed text is cut without std/text ([3ae1c87](https://github.com/Tuntii/kilim/commit/3ae1c874a21c617e5328ea4ae8f8b30a94b46a12))

### Performance

* **x11:** the system's fonts are kept in lists, for smaller programs ([412e6c4](https://github.com/Tuntii/kilim/commit/412e6c487fbadbf4306adc4709d90759dbc7badf))

## [0.32.0](https://github.com/Tuntii/kilim/compare/v0.31.0...v0.32.0) (2026-12-28)

### Features

* **win32:** what an IME composes is drawn in the field ([69a4832](https://github.com/Tuntii/kilim/commit/69a483203b5c680997b127732fc2c8e6ae9a0f0a))

## [0.31.0](https://github.com/Tuntii/kilim/compare/v0.30.0...v0.31.0) (2026-12-28)

### Features

* **autocomplete:** a text field that offers matching options ([58b361c](https://github.com/Tuntii/kilim/commit/58b361cb827373213b370edcd0fb50ca128b692e))

## [0.30.0](https://github.com/Tuntii/kilim/compare/v0.29.1...v0.30.0) (2026-12-28)

### Features

* menu bar item on macOS ([ae1f80d](https://github.com/Tuntii/kilim/commit/ae1f80d71d835efb5d0182d92f371288cddf8a5a))
* notification area icon on Windows ([69935cd](https://github.com/Tuntii/kilim/commit/69935cd746fbf7a23c838f8398e9e9164c739d11))
* tray icon on Linux, one serve_tray for all three, smokes in CI ([d2f549a](https://github.com/Tuntii/kilim/commit/d2f549a85619becd05f0afacd4ce10ab049d9190))
* **tray:** the tray hangs on the window and shares its loop ([949110c](https://github.com/Tuntii/kilim/commit/949110cbedf583db147bdb3465c90993705f025c))

### Bug Fixes

* catalogue the tray's class_addMethod crash code ([33bba59](https://github.com/Tuntii/kilim/commit/33bba59020daebbc14e30fb4bbb84078d511c652))

## [0.29.1](https://github.com/Tuntii/kilim/compare/v0.29.0...v0.29.1) (2026-12-28)

### Bug Fixes

* **font:** Kilim Mono's m and r are drawn for their cell ([89be2fb](https://github.com/Tuntii/kilim/commit/89be2fbf243ad6aa2db3906e099c56c79514b6f2))

## [0.29.0](https://github.com/Tuntii/kilim/compare/v0.28.0...v0.29.0) (2026-12-28)

### Features

* Kilim Mono, a monospace typeface to choose ([f8d18fc](https://github.com/Tuntii/kilim/commit/f8d18fc81908dfce60fcca1bc87102ecc9b80798))
* **text-area:** indent, for Tab and Shift+Tab in the text ([1c926a3](https://github.com/Tuntii/kilim/commit/1c926a3398af8ba58bce84c3e2226aaa9cf008d5))
* **text:** a size and a typeface for one text field or area ([4f31197](https://github.com/Tuntii/kilim/commit/4f311970cae289dadbda01ae420a82c04bce4f8c))

### Bug Fixes

* **macos:** Control+Tab reaches the window, and goes on from a text with indent ([5326f13](https://github.com/Tuntii/kilim/commit/5326f133da1baf0a83b1cbf0bc10db4fb2ed261c))

## [0.28.0](https://github.com/Tuntii/kilim/compare/v0.27.0...v0.28.0) (2026-12-28)

### Features

* **password-field:** a text field that shows dots ([2480e6f](https://github.com/Tuntii/kilim/commit/2480e6f063fbad73ec64f74386d735c9fb6b4d81))
* **table:** a table with columns that sort ([60777c9](https://github.com/Tuntii/kilim/commit/60777c99410557df80b1eae7f2c67281276ec879))
* **text-area:** find a text, on and back ([4d3747f](https://github.com/Tuntii/kilim/commit/4d3747fbc39323667031651e767ae4874c5519ae))

## [0.27.0](https://github.com/Tuntii/kilim/compare/v0.26.0...v0.27.0) (2026-12-27)

### Features

* **text:** Kilim.font_size, the size of all text ([3cb60da](https://github.com/Tuntii/kilim/commit/3cb60da4fed350bcb0c61111eaa3070c74cc8c43))
* **window:** several windows, looked after by one run ([ba11d09](https://github.com/Tuntii/kilim/commit/ba11d09cca682d97d5f02dd6263000dbe46765ff))

## [0.26.0](https://github.com/Tuntii/kilim/compare/v0.25.4...v0.26.0) (2026-12-27)

### Features

* **mask-field:** a text field that keeps a pattern, amounts of money included ([577e275](https://github.com/Tuntii/kilim/commit/577e275c39d27f98bddb71f825a5986eb1e07f0a))
* **window:** an icon, a smallest size, on top, and windows without a frame, a taskbar button or the focus ([9dce01c](https://github.com/Tuntii/kilim/commit/9dce01cfd13065a51264d5d3001b6556e40349e4))

### Bug Fixes

* **macos:** a window's own class names no new fatal reason ([7fa2005](https://github.com/Tuntii/kilim/commit/7fa200597a6d3a0785a7a242bef38070e086b5b6))
* **ui:** a note is drawn at once, also when nothing else changed ([33df2a5](https://github.com/Tuntii/kilim/commit/33df2a5dddcfc47a1d6851b2a0aa08a373371336))
* **x11:** a letter keeps its edge when only a part of the window is painted ([0ab321a](https://github.com/Tuntii/kilim/commit/0ab321a1cba1549be5689bba3c55a4434a9045b7))

## [0.25.4](https://github.com/Tuntii/kilim/compare/v0.25.3...v0.25.4) (2026-12-25)

### Bug Fixes

* **number:** an arrow that goes no further is dimmed as soon as the value is taken ([547dcf8](https://github.com/Tuntii/kilim/commit/547dcf8a1c28182830996539f314acd73bac18bb))

## [0.25.3](https://github.com/Tuntii/kilim/compare/v0.25.2...v0.25.3) (2026-12-25)

### Bug Fixes

* **canvas:** text cut at the edge of a pane leaves no row of pixels past it ([0c29d42](https://github.com/Tuntii/kilim/commit/0c29d42f028a225faf88f56f5a3977dd00669819))
* **macos:** a text that is not UTF-8 no longer ends the app ([3e2b9ea](https://github.com/Tuntii/kilim/commit/3e2b9ea8535062a82c59c9f1b5ed0715d1ed9306))
* **slider:** a value or limit that is no number, such as 0 / 0, no longer sticks ([18bfec6](https://github.com/Tuntii/kilim/commit/18bfec6f84184342f0a0f2c3e69e95ce2ec2eb68))
* **split-pane:** a position that is no number leaves the line where it is ([b4e564e](https://github.com/Tuntii/kilim/commit/b4e564ea89e746246ccf14907d99644fd733ab63))
* **tabs:** a page there is no room for has no height, not one below zero ([e444a50](https://github.com/Tuntii/kilim/commit/e444a50e8cabf1ed0b1d23e919c899b906765f82))
* **ui:** after a release, the row under a pointer that rests is marked ([b819450](https://github.com/Tuntii/kilim/commit/b81945015a61dc26dcf39c4e2bba2676417aa67e))
* **ui:** the row under the pointer is marked after a press another window ended ([aeda125](https://github.com/Tuntii/kilim/commit/aeda125ea2308234d94f2dfa8e681fb2d34b2d69))

## [0.25.2](https://github.com/Tuntii/kilim/compare/v0.25.1...v0.25.2) (2026-12-24)

### Performance

* **canvas:** a rendered path keeps only the pixels it covers ([6e05135](https://github.com/Tuntii/kilim/commit/6e051355cdd9ca6aa4c43c5840086ea212fb9aee))

## [0.25.1](https://github.com/Tuntii/kilim/compare/v0.25.0...v0.25.1) (2026-12-24)

### Bug Fixes

* **canvas:** a chart that needs more than 64 MB is not rendered again in every frame ([d4fbde7](https://github.com/Tuntii/kilim/commit/d4fbde76119af34b436161fe49fcf5e6051e5c53)), closes [#275](https://github.com/Tuntii/kilim/issues/275)
* **dropdown:** an option added to the app's array while the list is open does not end the app ([5d99eb0](https://github.com/Tuntii/kilim/commit/5d99eb0c771cbadec333ddc3f6c2841dd7c21714)), closes [#274](https://github.com/Tuntii/kilim/issues/274)
* **scroll:** what gets the focus in a Scroll inside a Scroll comes into view ([3377e77](https://github.com/Tuntii/kilim/commit/3377e77bad28425f8b914c6525a068c91916c6de)), closes [#276](https://github.com/Tuntii/kilim/issues/276)
* **text:** a selection dragged past the end of a text box goes on while the mouse rests ([7423c68](https://github.com/Tuntii/kilim/commit/7423c680157e280b5c17ee23ca312916220afd4c)), closes [#278](https://github.com/Tuntii/kilim/issues/278)
* **widgets:** a line break in a text of one line is drawn as a space ([b09cb0d](https://github.com/Tuntii/kilim/commit/b09cb0df1be2baba2f5acc3c9beaad4308113d52)), closes [#277](https://github.com/Tuntii/kilim/issues/277)

## [0.25.0](https://github.com/Tuntii/kilim/compare/v0.24.0...v0.25.0) (2026-12-24)

### Features

* **area:** a selection dragged past the edge goes on while the pointer rests ([46924f9](https://github.com/Tuntii/kilim/commit/46924f996706ab8dcd88ece1a946f739eca8eadc)), closes [#160](https://github.com/Tuntii/kilim/issues/160)
* **inbox:** send answers whether the window took the value ([14fbf20](https://github.com/Tuntii/kilim/commit/14fbf205c11ef8b5d64d8f7f53da096b486ccb0e)), closes [#156](https://github.com/Tuntii/kilim/issues/156)
* **jpeg:** show photos the way up their EXIF data says ([3b27fb6](https://github.com/Tuntii/kilim/commit/3b27fb6e5096b93d58b34924018d72a55590f768)), closes [#205](https://github.com/Tuntii/kilim/issues/205)
* **list:** typed letters go to the row that starts with them, in dropdowns too ([344f8a5](https://github.com/Tuntii/kilim/commit/344f8a5e1c88a875f604d231934d3b094bd3ee5d)), closes [#164](https://github.com/Tuntii/kilim/issues/164)
* **markdown:** on_over tells where the link under the pointer leads ([61a06a7](https://github.com/Tuntii/kilim/commit/61a06a7a7d4333cdf3ec42913c534612ac846ebb)), closes [#152](https://github.com/Tuntii/kilim/issues/152)
* **style:** the focus ring is for the keyboard, no line through a checked setting, more contrast ([c82c842](https://github.com/Tuntii/kilim/commit/c82c842d3d19c8c92254ed552133a64177e274eb)), closes [#147](https://github.com/Tuntii/kilim/issues/147) [#159](https://github.com/Tuntii/kilim/issues/159) [#173](https://github.com/Tuntii/kilim/issues/173)
* tab titles that do not fit scroll, and a label that does not fit ends in an ellipsis ([03f625d](https://github.com/Tuntii/kilim/commit/03f625da72fc84c3aa50115f3ff7ddaf2ec576a3)), closes [#150](https://github.com/Tuntii/kilim/issues/150) [#151](https://github.com/Tuntii/kilim/issues/151)
* texts, blocks, options and ranges can be changed after a widget is made ([a3bf244](https://github.com/Tuntii/kilim/commit/a3bf244d95d64484a6ec551dcdc3e19ec384c59e)), closes [#174](https://github.com/Tuntii/kilim/issues/174)
* **text:** Shift+click, a third click, drags by words, word deletion, Tab selects, and a menu ([451354e](https://github.com/Tuntii/kilim/commit/451354ee04b60ac38d4a1aec81809b09e9dd5502)), closes [#161](https://github.com/Tuntii/kilim/issues/161) [#162](https://github.com/Tuntii/kilim/issues/162) [#165](https://github.com/Tuntii/kilim/issues/165) [#171](https://github.com/Tuntii/kilim/issues/171)
* **text:** text fields that are only read, and a longest length ([54823af](https://github.com/Tuntii/kilim/commit/54823af8b179aa6d548895681fbb3df311c35e85))
* **widget:** visible = false hides a widget without taking it out ([2688da2](https://github.com/Tuntii/kilim/commit/2688da2b041788d77a843bb2b9aba81133f4831a)), closes [#149](https://github.com/Tuntii/kilim/issues/149)
* **window:** size, place and full screen, on_end, and the system's motion, wheel and caret ([dc1869c](https://github.com/Tuntii/kilim/commit/dc1869c5008fadb70a4af84c7856584416182ac1)), closes [#168](https://github.com/Tuntii/kilim/issues/168) [#170](https://github.com/Tuntii/kilim/issues/170) [#172](https://github.com/Tuntii/kilim/issues/172)
* **x11:** a desktop tells one app from another ([99740e1](https://github.com/Tuntii/kilim/commit/99740e1ed47d560ffac9f156dcfb1753bf515a9f)), closes [#153](https://github.com/Tuntii/kilim/issues/153)
* **x11:** what is selected can be pasted with the middle button ([6e6e851](https://github.com/Tuntii/kilim/commit/6e6e851b7a32452b4426ba9a9fb1d1ae7986bb10)), closes [#154](https://github.com/Tuntii/kilim/issues/154)

### Bug Fixes

* **area:** a caret set before the window opens is in view ([85b18b8](https://github.com/Tuntii/kilim/commit/85b18b8bdf54fbcb384d692e48a842477a1609ed)), closes [#189](https://github.com/Tuntii/kilim/issues/189)
* **area:** a double click on an empty last line selects nothing ([fc930b3](https://github.com/Tuntii/kilim/commit/fc930b316c1d79e54fbd0115bb88148fd07a163f)), closes [#187](https://github.com/Tuntii/kilim/issues/187)
* **area:** a line breaks after a tab, and the next word stays whole ([9621bb9](https://github.com/Tuntii/kilim/commit/9621bb9e3ff055652b0fa6389dbabec8dd3daeaf)), closes [#191](https://github.com/Tuntii/kilim/issues/191)
* **area:** another width leaves the text where it was being read ([1ec0919](https://github.com/Tuntii/kilim/commit/1ec091941f2144d250c7a0ace26bf4dcf8fe82c9)), closes [#190](https://github.com/Tuntii/kilim/issues/190)
* **canvas:** a draw that returns early no longer ends the app ([55669a1](https://github.com/Tuntii/kilim/commit/55669a1b5c697a8a1dc66ed09d5cada075f5391a)), closes [#228](https://github.com/Tuntii/kilim/issues/228)
* **canvas:** a round box that changes size no longer fills the memory ([52437aa](https://github.com/Tuntii/kilim/commit/52437aa3ed8901a055c2e135754417370565503e)), closes [#199](https://github.com/Tuntii/kilim/issues/199)
* **css:** a few kilobytes of stylesheet cannot make millions of rules ([f0bcb42](https://github.com/Tuntii/kilim/commit/f0bcb42e88d222a52c314dd5a8cb425a450e9946)), closes [#146](https://github.com/Tuntii/kilim/issues/146)
* **css:** a gradient reaches a background through a second variable or a fallback ([5ae1428](https://github.com/Tuntii/kilim/commit/5ae1428327ebb2d69871c28dc3300d656dcf114b)), closes [#178](https://github.com/Tuntii/kilim/issues/178)
* **css:** a sheet may begin with a byte order mark ([af97cde](https://github.com/Tuntii/kilim/commit/af97cde25bc00d36076e281470d1ac11298e1ee4)), closes [#176](https://github.com/Tuntii/kilim/issues/176)
* **css:** a widget's gradient fills the parts that take its background ([8192898](https://github.com/Tuntii/kilim/commit/81928981e67b2ffc3add678522a3379b50a00aac)), closes [#193](https://github.com/Tuntii/kilim/issues/193)
* **css:** border takes the colour first from a variable too ([58e2c23](https://github.com/Tuntii/kilim/commit/58e2c232f92507301fdc40f3c08edd15e0a611dc)), closes [#179](https://github.com/Tuntii/kilim/issues/179)
* **css:** variables made from others follow [@dark](https://github.com/dark) and later lines ([bc482d5](https://github.com/Tuntii/kilim/commit/bc482d5a9216c788de156a5ebe0c221959c1f694)), closes [#197](https://github.com/Tuntii/kilim/issues/197)
* **dialog:** a question asked from a dialog covers it instead of closing it ([e6b1ed4](https://github.com/Tuntii/kilim/commit/e6b1ed4bec85e817692bc86f4b56a62f5a4979b0)), closes [#169](https://github.com/Tuntii/kilim/issues/169)
* **dropdown:** the pointer and the keys move one mark in the open list ([d082de1](https://github.com/Tuntii/kilim/commit/d082de13c0fa1faa5c6a0911f425a09d05d7243a)), closes [#195](https://github.com/Tuntii/kilim/issues/195)
* **file-dialog:** only the desktop's portal can say what the user picked ([0e99504](https://github.com/Tuntii/kilim/commit/0e99504162fb521f48327c924c533569a133b0b7)), closes [#210](https://github.com/Tuntii/kilim/issues/210)
* **file-dialog:** zenity opens when the desktop's portal has no dialog to show ([b0bf4e5](https://github.com/Tuntii/kilim/commit/b0bf4e589e49f877bf2751f7e4eb8fd97faf5563)), closes [#211](https://github.com/Tuntii/kilim/issues/211)
* **image:** a photo shown with a radius is let go when the app drops it ([67ef784](https://github.com/Tuntii/kilim/commit/67ef784ef895bf089d3df2b71b271d9102c158a9)), closes [#201](https://github.com/Tuntii/kilim/issues/201)
* **image:** a PNG with a very large gamma value no longer ends the app ([9ad6e65](https://github.com/Tuntii/kilim/commit/9ad6e65cb619dfa3666b11f8cd1f9cf1faefcefa)), closes [#232](https://github.com/Tuntii/kilim/issues/232)
* **image:** panoramas and long screenshots are read and drawn ([affbc76](https://github.com/Tuntii/kilim/commit/affbc76b143d0a116058cd1fccf632f019ba7fcd)), closes [#183](https://github.com/Tuntii/kilim/issues/183)
* **image:** thin lines stay when a picture is shown small ([e49c804](https://github.com/Tuntii/kilim/commit/e49c8044883522dd6c07746cdebd7593170f7d1d)), closes [#157](https://github.com/Tuntii/kilim/issues/157)
* **jpeg:** decoding takes time in proportion to the file ([8b4ee08](https://github.com/Tuntii/kilim/commit/8b4ee088a80088a34dab09c64f838624afd82af5)), closes [#203](https://github.com/Tuntii/kilim/issues/203)
* **keys:** a key that puts the focus into a text field types nothing there ([2bf46f0](https://github.com/Tuntii/kilim/commit/2bf46f0f9e7bcef40f4189f38da46a7ac2cdf76a)), closes [#217](https://github.com/Tuntii/kilim/issues/217)
* **label:** a line break in a label without wrap gets the room for its line ([959daa2](https://github.com/Tuntii/kilim/commit/959daa2f89851fa897380bab786603ced70969dc)), closes [#222](https://github.com/Tuntii/kilim/issues/222)
* **label:** a wrapping label that gets a new text keeps its height and the scroll its place ([0a920ef](https://github.com/Tuntii/kilim/commit/0a920ef47629e819c0a1858aae55a0a6767f873d)), closes [#239](https://github.com/Tuntii/kilim/issues/239) [#223](https://github.com/Tuntii/kilim/issues/223)
* **layout:** a widget put into another container leaves the one it was in ([3cb3ebb](https://github.com/Tuntii/kilim/commit/3cb3ebb114048791aaca73238c4ad9c5c9c87df4)), closes [#221](https://github.com/Tuntii/kilim/issues/221)
* **markdown:** a link whose address has a space in it opens ([d8082e5](https://github.com/Tuntii/kilim/commit/d8082e59b8625a87538ad29bce41f4040bf7a354)), closes [#204](https://github.com/Tuntii/kilim/issues/204)
* **path:** a path larger than four million pixels is drawn, in tiles ([e09430a](https://github.com/Tuntii/kilim/commit/e09430ad88a7138f81e4c09c124f0c7340142408)), closes [#202](https://github.com/Tuntii/kilim/issues/202)
* **scroll:** reveal shows a widget that was only just added ([8652eb1](https://github.com/Tuntii/kilim/commit/8652eb1a27cfc5ca509210a56f858988fd904c47)), closes [#224](https://github.com/Tuntii/kilim/issues/224)
* **style:** a class on the page restyles a menu that is open ([162ac28](https://github.com/Tuntii/kilim/commit/162ac28b8c79af3fa1b8f983d4b714dbae3b39c6)), closes [#180](https://github.com/Tuntii/kilim/issues/180)
* **style:** a colour that fades in or out no longer turns grey on the way ([e6dc308](https://github.com/Tuntii/kilim/commit/e6dc308af23d9c3c8e6dfe945ea9f41d47c4665f)), closes [#196](https://github.com/Tuntii/kilim/issues/196)
* **style:** a sheet's own accent, fg and bg are drawn everywhere ([5a83b7c](https://github.com/Tuntii/kilim/commit/5a83b7c5f97d252caa84f30fe707804407fc1cc7)), closes [#198](https://github.com/Tuntii/kilim/issues/198)
* **style:** an unknown variable in a widget's own style is told of ([71f2979](https://github.com/Tuntii/kilim/commit/71f29791c09a879f09d27626813ec750735f64ab)), closes [#142](https://github.com/Tuntii/kilim/issues/142)
* **style:** every part draws its shadow and its border ([1a449d2](https://github.com/Tuntii/kilim/commit/1a449d2b06e9195c2334f3f0bc439e106f9a50e3)), closes [#194](https://github.com/Tuntii/kilim/issues/194)
* **text:** a size of 0 is text too small to see, not the end of the app ([4bd767d](https://github.com/Tuntii/kilim/commit/4bd767d59870f85578a29cd50b761b4623157188)), closes [#226](https://github.com/Tuntii/kilim/issues/226)
* **text:** a typeface file that is cut short or damaged no longer ends the app ([edd8414](https://github.com/Tuntii/kilim/commit/edd841417165326c4860d4801e3d6010bebf3f0f)), closes [#227](https://github.com/Tuntii/kilim/issues/227)
* **textbox:** a click calls no on_change where the first text was not UTF-8 ([a521bcc](https://github.com/Tuntii/kilim/commit/a521bccd12d660bb9ab9c8649a6b445137846ff6)), closes [#175](https://github.com/Tuntii/kilim/issues/175)
* **text:** caret, selection and clicks are where right-to-left letters are drawn ([202dac9](https://github.com/Tuntii/kilim/commit/202dac99483a57499bc8924b1f9ffbf2a4d1f3c7)), closes [#206](https://github.com/Tuntii/kilim/issues/206)
* **text:** every kind of line break is one, also Word's Shift+Enter ([9b3a776](https://github.com/Tuntii/kilim/commit/9b3a776d486ea031255ff82579a3108744f01b15)), closes [#192](https://github.com/Tuntii/kilim/issues/192)
* **text:** long texts no longer fill the memory ([d0d9446](https://github.com/Tuntii/kilim/commit/d0d94466466fb32ce8735ceca0bd48ec4fe5bc30)), closes [#200](https://github.com/Tuntii/kilim/issues/200)
* **text:** one undo takes back a word typed over a selection ([e3a3ef3](https://github.com/Tuntii/kilim/commit/e3a3ef39ea7117b6b9ce365688c3cd1119c42358)), closes [#188](https://github.com/Tuntii/kilim/issues/188)
* **ui:** lists, menus and the colour picker close when another window gets the keyboard ([3973383](https://github.com/Tuntii/kilim/commit/3973383664e9a0591ed92fb6f7527f57c2953c9d)), closes [#219](https://github.com/Tuntii/kilim/issues/219)
* **ui:** the caret goes when another window gets the keyboard ([0837e45](https://github.com/Tuntii/kilim/commit/0837e455d80fc86a0bd55885a6aa4415b5313e7b)), closes [#218](https://github.com/Tuntii/kilim/issues/218)
* **win32:** a maximized window that was hidden comes back maximized ([a38cbe5](https://github.com/Tuntii/kilim/commit/a38cbe5396693f6eb9ddc21e69b281d8c30b502b)), closes [#213](https://github.com/Tuntii/kilim/issues/213)
* **win32:** a new display scale lays the window out again when its size stays ([9567882](https://github.com/Tuntii/kilim/commit/9567882811f38b98875665c17f6d57baebb539b1)), closes [#212](https://github.com/Tuntii/kilim/issues/212)
* **win32:** a picture of a minimized window no longer ends the app ([889aeb8](https://github.com/Tuntii/kilim/commit/889aeb8e2218e294fd0a196258de8ddf65ab3dd3)), closes [#229](https://github.com/Tuntii/kilim/issues/229)
* **win32:** a picture's edge no longer depends on what was drawn before it ([7669294](https://github.com/Tuntii/kilim/commit/7669294e3899a951c27cb14d414122de15a7bb08)), closes [#182](https://github.com/Tuntii/kilim/issues/182)
* **win32:** a program for another system that uses kilim/win32 links no ole32 ([5ce88f3](https://github.com/Tuntii/kilim/commit/5ce88f3db9911d1214dbdc8e50df64ceff11a5da))
* **win32:** an app may declare CoCreateInstance itself ([0dbe12a](https://github.com/Tuntii/kilim/commit/0dbe12abdb49d93e936697f813d80daad77171ee))
* **win32:** timers and inboxes go on while the window is moved or its menu is open ([0d96e5e](https://github.com/Tuntii/kilim/commit/0d96e5e4d07acb6451590a9191a0f7f97ca58e68)), closes [#220](https://github.com/Tuntii/kilim/issues/220)
* **window:** many inbox values no longer freeze the window or lose typed letters ([3d598aa](https://github.com/Tuntii/kilim/commit/3d598aa04ffafa899818af3318d52f2ae2cf0d2d)), closes [#234](https://github.com/Tuntii/kilim/issues/234)
* **window:** run returns when the window was closed before it ([94c774b](https://github.com/Tuntii/kilim/commit/94c774b744476b5cb1eff079524335016a3b8d89)), closes [#230](https://github.com/Tuntii/kilim/issues/230)
* **windows:** copied text has Windows' line ends ([8dd17d2](https://github.com/Tuntii/kilim/commit/8dd17d28bb952cd870a21dd8292ee0fee63079bb)), closes [#215](https://github.com/Tuntii/kilim/issues/215)
* **windows:** copy and paste wait for a program that has the clipboard open ([c30d3ec](https://github.com/Tuntii/kilim/commit/c30d3ec844d550a3e3ac0a1e0b1280f49728102b)), closes [#214](https://github.com/Tuntii/kilim/issues/214)
* **x11:** an app outlives its input method ([003151e](https://github.com/Tuntii/kilim/commit/003151e2822b1458470dfb778be26b2486f8f603)), closes [#237](https://github.com/Tuntii/kilim/issues/237)
* **x11:** the input method gets keys only while a text field has the focus ([1d28f93](https://github.com/Tuntii/kilim/commit/1d28f937db154c8a35135a57362d82d8b315971c)), closes [#207](https://github.com/Tuntii/kilim/issues/207)
* **x11:** the keypad moves the caret with Num Lock off ([b9a59ee](https://github.com/Tuntii/kilim/commit/b9a59ee892b615768c984698f7c4f54b4d813511)), closes [#209](https://github.com/Tuntii/kilim/issues/209)

### Performance

* **area:** typing stays quick in a long text without spaces ([3fe321b](https://github.com/Tuntii/kilim/commit/3fe321b0106e49639394b4a6c55c5831b863c811)), closes [#235](https://github.com/Tuntii/kilim/issues/235)
* **label:** a text that fits is not measured again to place it ([c7713ea](https://github.com/Tuntii/kilim/commit/c7713eabb409bab7b4ee438d39be1685d0bf33ab))
* **path:** a chart's line of thousands of points no longer takes seconds ([17bef02](https://github.com/Tuntii/kilim/commit/17bef02ed1d5f3ca9e552042e118b467399f0026)), closes [#158](https://github.com/Tuntii/kilim/issues/158)

## [0.24.0](https://github.com/Tuntii/kilim/compare/v0.23.0...v0.24.0) (2026-12-24)

### Features

* **form:** rows can be inserted and removed ([437c6da](https://github.com/Tuntii/kilim/commit/437c6da5ed06f17cf2215e30e1c79ff9f324a2e1)), closes [#148](https://github.com/Tuntii/kilim/issues/148)
* **input:** shortcuts with F1 to F12, digits, plus, minus, comma and Alt ([91e9b86](https://github.com/Tuntii/kilim/commit/91e9b860f8a762108c90ebea68e8634860242105)), closes [#166](https://github.com/Tuntii/kilim/issues/166) [#216](https://github.com/Tuntii/kilim/issues/216) [#208](https://github.com/Tuntii/kilim/issues/208)
* **scroll:** the keyboard scrolls, and a click beside the thumb moves by a page ([976c519](https://github.com/Tuntii/kilim/commit/976c5196e4ad6de357b251f48027564c06505698)), closes [#163](https://github.com/Tuntii/kilim/issues/163)
* **tabs:** pages can be added, removed and renamed ([284c88c](https://github.com/Tuntii/kilim/commit/284c88c1538f52732fff0e25df2ebb4fea4be5a8)), closes [#167](https://github.com/Tuntii/kilim/issues/167)

## [0.23.0](https://github.com/Tuntii/kilim/compare/v0.22.1...v0.23.0) (2026-12-24)

### Features

* **input:** the wheel's event says which keys are held ([f055fc2](https://github.com/Tuntii/kilim/commit/f055fc28f8f4aeb837fb8a837d93e7f21acdbfe8))
* **list-view:** on_open for a double click and Enter, and Home and End; the focus ring follows the row's corners ([15fe4b9](https://github.com/Tuntii/kilim/commit/15fe4b9e439bfff309aaa5a3b31b9978b9fdd0e1)), closes [#155](https://github.com/Tuntii/kilim/issues/155) [#164](https://github.com/Tuntii/kilim/issues/164)

### Bug Fixes

* **access:** a screen reader's NaN or smallest Int32 no longer ends the app ([3e6e10e](https://github.com/Tuntii/kilim/commit/3e6e10ee481359ecbd5ec145da81da077995d361)), closes [#185](https://github.com/Tuntii/kilim/issues/185) [#186](https://github.com/Tuntii/kilim/issues/186)
* **canvas:** Color[#mix](https://github.com/Tuntii/kilim/issues/mix) and Path[#arc](https://github.com/Tuntii/kilim/issues/arc) take a number that is none ([bb97123](https://github.com/Tuntii/kilim/commit/bb97123d8cc5a76a7ec7a0ac821a2d16b3f2f5cc)), closes [#225](https://github.com/Tuntii/kilim/issues/225) [#231](https://github.com/Tuntii/kilim/issues/231)
* **image:** too few bytes raise, and a large photo can be scaled to one pixel ([a739a59](https://github.com/Tuntii/kilim/commit/a739a5928a864e1794bcede7c23fb204977d188f)), closes [#184](https://github.com/Tuntii/kilim/issues/184) [#233](https://github.com/Tuntii/kilim/issues/233)
* **list-view:** changing the app's array, or choosing a row early, no longer ends the app ([d5d6438](https://github.com/Tuntii/kilim/commit/d5d6438638f75126e8632ed8ae2c0047ca8422b8)), closes [#238](https://github.com/Tuntii/kilim/issues/238) [#240](https://github.com/Tuntii/kilim/issues/240)
* **number-field:** ten steps of a value with many decimals no longer end the app ([63923bc](https://github.com/Tuntii/kilim/commit/63923bcbbe3f1aa21a2f5f7382e44b58c04755d6)), closes [#236](https://github.com/Tuntii/kilim/issues/236)
* **number-field:** the rounding error of a limit or step is not taken for decimals ([3709c6e](https://github.com/Tuntii/kilim/commit/3709c6e0f4e3a7b44928d6e69675d2cc4881992f)), closes [#181](https://github.com/Tuntii/kilim/issues/181)

## [0.22.1](https://github.com/Tuntii/kilim/compare/v0.22.0...v0.22.1) (2026-12-24)

### Bug Fixes

* **image:** a new corner radius shows at once ([32d12e5](https://github.com/Tuntii/kilim/commit/32d12e5d4671f9a27f42c39772e48135af97ea4c))

## [0.22.0](https://github.com/Tuntii/kilim/compare/v0.21.0...v0.22.0) (2026-12-23)

### Features

* **toast:** messages at the bottom of the window ([aac48cb](https://github.com/Tuntii/kilim/commit/aac48cb797cc7b68c123dd0efcd1624b882887cb))

## [0.21.0](https://github.com/Tuntii/kilim/compare/v0.20.3...v0.21.0) (2026-12-23)

### Features

* **win32:** screen readers read every widget, and a text by its letters ([76f0f73](https://github.com/Tuntii/kilim/commit/76f0f73a70ef530efb2d129d89e4c81ae2f0ccf3))

### Bug Fixes

* **color-field:** pick takes what it took in 0.20.0 ([3d3b001](https://github.com/Tuntii/kilim/commit/3d3b001dbf48fe549289e828faf8d1f1a20cee57))

### Performance

* **win32:** reading a text to a screen reader comes with the first text field ([aed8d8e](https://github.com/Tuntii/kilim/commit/aed8d8e81ef78f410340be9e62564779b06bc49d))

## [0.20.3](https://github.com/Tuntii/kilim/compare/v0.20.2...v0.20.3) (2026-12-23)

### Performance

* **x11:** libXi is loaded when the pointer comes, not as the window opens ([4923da2](https://github.com/Tuntii/kilim/commit/4923da2722afaf230fa7fec8e2b10f96629c401a))

## [0.20.2](https://github.com/Tuntii/kilim/compare/v0.20.1...v0.20.2) (2026-12-23)

### Bug Fixes

* **win32:** a driver's colour filter no longer adds up from frame to frame ([45b680b](https://github.com/Tuntii/kilim/commit/45b680b7aca11eb3c44dbac39221172c6121e785))

## [0.20.1](https://github.com/Tuntii/kilim/compare/v0.20.0...v0.20.1) (2026-12-23)

### Performance

* a program carries no widget it never makes ([877633f](https://github.com/Tuntii/kilim/commit/877633f00260fd8b2b5391e4c80383fd4917dba4))
* the default rules of a new widget are read when it is made ([e12f117](https://github.com/Tuntii/kilim/commit/e12f1178b923da04f1b379675355898380371528))

## [0.20.0](https://github.com/Tuntii/kilim/compare/v0.19.0...v0.20.0) (2026-12-23)

### Features

* a colour field ([a9cb448](https://github.com/Tuntii/kilim/commit/a9cb4488361bf9f76cd3394aae579e2a30c386f9))
* a Markdown view ([3c43076](https://github.com/Tuntii/kilim/commit/3c430760e06b96d97be89044124f023c36b106b7))
* a number field ([ec959dd](https://github.com/Tuntii/kilim/commit/ec959dd7a89f84073bcf534d92bf7515a0d30803))
* a split pane ([7807e47](https://github.com/Tuntii/kilim/commit/7807e4778e94822b3dd7afed0eb03ebba5c3b950))
* copy and paste text over 1 MB on Linux ([77e0238](https://github.com/Tuntii/kilim/commit/77e0238ebab0294a4b50a5dcd5a65947b6484456))
* follow the system's dark setting on Linux, and hear of a change on every platform ([59ccfc1](https://github.com/Tuntii/kilim/commit/59ccfc18ba80a560084d116f759bd7e986617d20))
* **form:** labels in one column, each on its field's text line ([ae4f830](https://github.com/Tuntii/kilim/commit/ae4f830e8ad3c11a60a6db91d39316b51804dc19))
* scroll by parts of a notch on Linux ([996d170](https://github.com/Tuntii/kilim/commit/996d17023eec4d8c4205106d584ab0ae51607afb))
* **win32:** screen readers are told of buttons, checkboxes, fields and lists ([450bad5](https://github.com/Tuntii/kilim/commit/450bad5471a04ebfecee702ad395cdaa124b314f))

### Bug Fixes

* **input:** end a press whose release went elsewhere ([e898d45](https://github.com/Tuntii/kilim/commit/e898d456c23021aea8ab734cf2d9b18cbc3708ec)), closes [#117](https://github.com/Tuntii/kilim/issues/117)
* **jpeg:** read fill bytes before a restart marker ([764746d](https://github.com/Tuntii/kilim/commit/764746ded725f6dcc0f8524120d412c5b722022f)), closes [#116](https://github.com/Tuntii/kilim/issues/116)
* **jpeg:** read RGB, CMYK and YCCK files in their own colours ([d9e4835](https://github.com/Tuntii/kilim/commit/d9e48356cb4c14f8feff0db808fbf069d088c1f2)), closes [#115](https://github.com/Tuntii/kilim/issues/115)
* **text:** forget the kept text areas when text measures change ([28dd5d6](https://github.com/Tuntii/kilim/commit/28dd5d6d185e38ade4a550de9101d38d943a827a))
* **text:** repaint all of a text whose glyphs leave its line ([9977a52](https://github.com/Tuntii/kilim/commit/9977a52f4e930a5aed9cf74de21b23454ce55375)), closes [#118](https://github.com/Tuntii/kilim/issues/118)
* **text:** the kept area of a text tells italic from upright ([5d3cf4a](https://github.com/Tuntii/kilim/commit/5d3cf4aab326918de7e06b77ec3f63d4c5c487e3))
* **win32:** an app starts on a Windows without the Visual C++ package ([e1c25f3](https://github.com/Tuntii/kilim/commit/e1c25f3789475e989f122cf56e04f75e065fb0be))
* **x11:** a press whose release went elsewhere ends on XInput moves too ([eb5d3da](https://github.com/Tuntii/kilim/commit/eb5d3da07fd756eeadf5adc848500c0605fa0843)), closes [#117](https://github.com/Tuntii/kilim/issues/117)
* **x11:** asking where a text leaves pixels no longer changes how others measure ([b6d8b0a](https://github.com/Tuntii/kilim/commit/b6d8b0a675d0b0286f402547cd89fe252b7ae695))

### Performance

* **text:** letters of Kilim Sans are recorded without asking how far they reach ([06dfec1](https://github.com/Tuntii/kilim/commit/06dfec193b27a72a2d42fb36448843df40dc9d3e)), closes [#123](https://github.com/Tuntii/kilim/issues/123)
* **win32:** the linker drops what nothing calls ([3dbbcc9](https://github.com/Tuntii/kilim/commit/3dbbcc9ace83ccce94524a31c3d29c1803cf0ff8))

## [0.19.0](https://github.com/Tuntii/kilim/compare/v0.18.1...v0.19.0) (2026-12-23)

### ⚠ BREAKING CHANGES

* the optional second backend and the build flag that selected
it are gone; the flag now has no effect and every program uses the system's own
backend. Drop the flag from build commands, and the libraries it needed from
what you install or ship. Code that imported that backend's modules or called
its library through `win.handle` has to use the native window. On Linux that
backend could also do what the X11 one cannot: run on Wayland without XWayland,
follow the system's dark setting, scroll smoothly with a trackpad, paste very
large text, run without an X server, and draw on displays that are not 24 or
32-bit TrueColor.

### Features

* one native backend on each platform ([cb65f2a](https://github.com/Tuntii/kilim/commit/cb65f2a968aa208dc2c1f43b172d5c8cf3c1f579))

### Bug Fixes

* **windows:** timers fire on time ([d3fc74f](https://github.com/Tuntii/kilim/commit/d3fc74f2eca48eabee1a3d84ad32cf294c3d4873))

## [0.18.1](https://github.com/Tuntii/kilim/compare/v0.18.0...v0.18.1) (2026-12-23)

### Bug Fixes

* with the optional second backend, sleep until a timer is due on Windows ([3dd7026](https://github.com/Tuntii/kilim/commit/3dd7026582edf27ceab235b8a16274a94dc3906c))

## [0.18.0](https://github.com/Tuntii/kilim/compare/v0.17.0...v0.18.0) (2026-12-22)

### Features

* **menu:** context menus ([6802b18](https://github.com/Tuntii/kilim/commit/6802b184daacec5620f83d80d0febb6e016f76ee))
* **widget:** disabled widgets ([de8faca](https://github.com/Tuntii/kilim/commit/de8facacb578c203d23a6179122dcab9950a95fc))
* **window:** file and folder dialogs ([b64f89d](https://github.com/Tuntii/kilim/commit/b64f89d3758d0b952f29954cbd8a3491532a0af4))

### Bug Fixes

* **d2d:** losing the GPU device twice in a row no longer closes the app ([0bbf45b](https://github.com/Tuntii/kilim/commit/0bbf45b9c6ad18e62ba60c18b388c01edeb7abcb))
* **d2d:** resizing after a graphics driver reset no longer closes the app ([d545c2a](https://github.com/Tuntii/kilim/commit/d545c2af1d33e8c2dc948cbbdbc9a03180b09b3b))
* **window:** a file saved to a USB drive gets its extension ([d630182](https://github.com/Tuntii/kilim/commit/d6301825aac4f35c461136b77fab14f6097b364a))
* **window:** a press let go over a file dialog has ended ([9d03251](https://github.com/Tuntii/kilim/commit/9d0325143608d10f04e593060dd2aff0d1649008))
* **window:** keep the shell's DLLs loaded after a file dialog ([1dc7b15](https://github.com/Tuntii/kilim/commit/1dc7b1508501edebf58d077f53bd20cd3ae50d2b))
* **window:** no popup opens under a file dialog ([b001fb5](https://github.com/Tuntii/kilim/commit/b001fb5f1c0ef2be0e348ca346ddb29b19b324d5))
* **window:** the hover ends when a file dialog opens ([84bb98e](https://github.com/Tuntii/kilim/commit/84bb98e19d768c48fbb97744955f9c2386c9d9df))

## [0.17.0](https://github.com/Tuntii/kilim/compare/v0.16.0...v0.17.0) (2026-12-22)

### Features

* **window:** on_close can keep a window open ([2f8c734](https://github.com/Tuntii/kilim/commit/2f8c7346366e51311b3a60b0d48f15b1a64e806d))

### Bug Fixes

* **dialog:** a long message wraps, and Cancel can be renamed ([6be05b3](https://github.com/Tuntii/kilim/commit/6be05b38579ca7d543f7c30e3c32c50426d98a18))
* **dialog:** a sheet can fade a message that does not scroll ([ea73ef4](https://github.com/Tuntii/kilim/commit/ea73ef42d4fea6fb4b39618c3cf4342cdb7fedfc))
* **text:** one key, one character, also for emoji and accents ([c059801](https://github.com/Tuntii/kilim/commit/c059801edd217144320e01fba252ae2218d3a476))
* **window:** close from a handler ends run ([b146b1a](https://github.com/Tuntii/kilim/commit/b146b1a9b95d2181e2996dae5274cb55f896a187))
* **window:** the hover ends when the pointer leaves the window ([b7cd8d4](https://github.com/Tuntii/kilim/commit/b7cd8d433a59992677b07b1a4d30973e5145855a))

## [0.16.0](https://github.com/Tuntii/kilim/compare/v0.15.2...v0.16.0) (2026-12-22)

### Features

* **scroll:** the scrollbar drags ([a45300e](https://github.com/Tuntii/kilim/commit/a45300e7f12ff626747cb921f276f6ed739fc636))
* **style:** a colour for each side of a border, and opacity on parts and in transitions ([ed5ef2f](https://github.com/Tuntii/kilim/commit/ed5ef2f9e209605c0cec48b093712e396389ecd7))
* **style:** opacity, and a radius for each corner and a border width for each side ([cd4f421](https://github.com/Tuntii/kilim/commit/cd4f421c2ad824bcc085a56b0dd9273f6c4227a6))

### Bug Fixes

* **image:** round the bottom of a pill as well as its top ([35f03c2](https://github.com/Tuntii/kilim/commit/35f03c25a2a7115506178ced24a8fc619ca060a5))
* **radio:** a click picks the option under it at any row height ([701df68](https://github.com/Tuntii/kilim/commit/701df6845411e17835ee08d27ada20bb76e67063))
* **scroll:** the scroll thumb stays visible over long content ([d2af635](https://github.com/Tuntii/kilim/commit/d2af63507f7e35d1c303f4bd15ef50b593b8d1cc))

## [0.15.2](https://github.com/Tuntii/kilim/compare/v0.15.1...v0.15.2) (2026-12-22)

### Bug Fixes

* **style:** let go of inline styles that are no longer used ([7e5ae33](https://github.com/Tuntii/kilim/commit/7e5ae3340523a0d2b9e654b99a4147b598785386))

### Performance

* **style:** start many colour transitions at once without a stall ([6d82348](https://github.com/Tuntii/kilim/commit/6d82348f827aceedc91b49e3e91345aa4eaa74e0))

## [0.15.1](https://github.com/Tuntii/kilim/compare/v0.15.0...v0.15.1) (2026-12-22)

### Bug Fixes

* **font:** redraw the cedilla, the foot of 2 and the spine of S ([5475995](https://github.com/Tuntii/kilim/commit/547599567657a883a2c5db4c77ef96539349e613))

## [0.15.0](https://github.com/Tuntii/kilim/compare/v0.14.0...v0.15.0) (2026-12-22)

### Features

* **font:** draw text in Kilim Sans and let an app choose its typeface ([ef734fd](https://github.com/Tuntii/kilim/commit/ef734fd19f39ad310dd235a646a0b03804ee8c74))

### Bug Fixes

* **d2d:** keep the weight of what stands in for an unreadable font ([525c474](https://github.com/Tuntii/kilim/commit/525c474a5b5c3a4e54c44854d524cd11d53bbedd))
* **font:** draw diagonals as heavy as the stems, not heavier ([bca1db9](https://github.com/Tuntii/kilim/commit/bca1db9c214e881f4b1acde825d4d3958283e1fc))
* **memory:** let go of images that left the screen ([9cf1170](https://github.com/Tuntii/kilim/commit/9cf1170a5f20820a9c347886317ac6e4aae2cf42))
* **text:** smooth glyphs the same way on every backend ([8a1fb94](https://github.com/Tuntii/kilim/commit/8a1fb94318fbb945487cffd6481a5b22b9c3de88))
* **ui:** draw a hover the frame itself moved in its own style ([9f6cebf](https://github.com/Tuntii/kilim/commit/9f6cebf473cd0c4c158065d7d28bb1599483bd16))
* **ui:** repaint the neighbours that share a pixel with a change ([4c17aa9](https://github.com/Tuntii/kilim/commit/4c17aa9b346ff0184bff510e6024d2a30b55b4fd))
* **x11:** clip to whole pixels ([4f1ecde](https://github.com/Tuntii/kilim/commit/4f1ecde82eea209f8aadfecdda7c961cace61258))
* **x11:** keep line heights as they were with hinted metrics ([501b242](https://github.com/Tuntii/kilim/commit/501b24226ea2374c1d05db97a879c5adc390f931))
* **x11:** let Cairo free the fonts it still knows ([f7649a2](https://github.com/Tuntii/kilim/commit/f7649a20053f068507f6cc9b3962ae16beba2b2b))

### Performance

* **macos:** copy a font file once, not for every size and weight ([79c671c](https://github.com/Tuntii/kilim/commit/79c671cf8dd98acb851b16030cd96137d250f0e1))
* **ui:** repaint and present each change on its own, not all between two ([edcb507](https://github.com/Tuntii/kilim/commit/edcb5071a67612037160fe7d19f2455a82e518f9))
* **x11:** shape a text once, not in every frame ([5638655](https://github.com/Tuntii/kilim/commit/56386559d8fd692ea0d4e27a28f3ba5df1980011))

## [0.14.0](https://github.com/Tuntii/kilim/compare/v0.13.0...v0.14.0) (2026-12-21)

### Features

* **canvas:** letter spacing and line height in Font ([bcb06e8](https://github.com/Tuntii/kilim/commit/bcb06e8d5570908427bb40ca43ee8bd787e35d8b))
* **css:** letter-spacing, line-height, text-align and cursor ([091f23c](https://github.com/Tuntii/kilim/commit/091f23ce30e8e470efdc6c58d6659e3db48fcd52))
* **label:** text-align ([8ddce4b](https://github.com/Tuntii/kilim/commit/8ddce4b2c2effb8e48b74cf797a1a8b14ed0069a))
* **window:** the pointer takes the hovered widget's cursor ([72bdb56](https://github.com/Tuntii/kilim/commit/72bdb56456238016aa6ed10e5379b2d03daa52a2))

### Bug Fixes

* **canvas:** a spacing-only font's line height comes from the core face ([0fe9e1a](https://github.com/Tuntii/kilim/commit/0fe9e1ae946dedc1dd62788318dff506600ba477))
* **label:** align wrapped lines by their ink, not trailing spaces ([1f7bd2f](https://github.com/Tuntii/kilim/commit/1f7bd2f5e5b12af941c2becf5796acc3fb7a8027))
* **mac:** set the cursor again on every pointer move ([8a0824e](https://github.com/Tuntii/kilim/commit/8a0824e217c366f566c3383d9aeca9a3fdeaefa0))
* **paint:** text ink covers glyphs a tight leading or negative spacing moves ([6f668fb](https://github.com/Tuntii/kilim/commit/6f668fbca71f83a74f3abb6355602b25b330432f))
* **report:** catalogue the stage-3 stylesheet errors ([9a44904](https://github.com/Tuntii/kilim/commit/9a449044ad9ea445a7f3bfc9a37e47d8ccb47d5a))
* **ui:** the pressed widget keeps its cursor while the button is held ([aa08280](https://github.com/Tuntii/kilim/commit/aa08280af44ff5ed0da9950a5192728d4e5432de))
* **window:** free the native cursors on close ([ea11397](https://github.com/Tuntii/kilim/commit/ea11397e35c46e484f3700c546e5a6e9cf501d31))
* **wrap:** count letter spacing between words ([c6578a6](https://github.com/Tuntii/kilim/commit/c6578a665877ad51892427a2e021fbe6f0d72976))

## [0.13.0](https://github.com/Tuntii/kilim/compare/v0.12.0...v0.13.0) (2026-12-21)

### Features

* **paint:** vector paths, filled and stroked, anti-aliased on every backend ([1df8b51](https://github.com/Tuntii/kilim/commit/1df8b5107f01057ed2e7f43abd1bf4b24bd2a936))

### Bug Fixes

* **image:** a growing copy is bilinear, not nearest pixel ([977807e](https://github.com/Tuntii/kilim/commit/977807e53ff7d4dc44f3ab37177ddf7eec5fd0e3))

### Performance

* image, paint and text caches drop the least lately used, not everything ([8e713c0](https://github.com/Tuntii/kilim/commit/8e713c00b5e7ae4ddd381dd671117e2d43640849))
* **win32:** smooth curves, a 1 ms timer for frame waits, a larger text cache, frame stats ([f966185](https://github.com/Tuntii/kilim/commit/f966185904e6bdb82372e902451167c1118e725d))

## [0.12.0](https://github.com/Tuntii/kilim/compare/v0.11.0...v0.12.0) (2026-12-20)

### Features

* **canvas:** gradients, rounded images and Style[#paint](https://github.com/Tuntii/kilim/issues/paint)_background ([92f23ee](https://github.com/Tuntii/kilim/commit/92f23eed9392ed50eff7e3eb2452903ddd66f12e))
* **image:** scaled, blurred, average_color and rounded copies ([3dbfae6](https://github.com/Tuntii/kilim/commit/3dbfae60c88a1f2d1c021041448f4b755de36ffd))
* **style:** linear-gradient() backgrounds ([454d86b](https://github.com/Tuntii/kilim/commit/454d86b83e5a184ada6a8f64b2efef1627085dce))
* **widgets:** gradient backgrounds everywhere a background is drawn; rounded images ([533bef1](https://github.com/Tuntii/kilim/commit/533bef1be4a5cf44a430943d3c699ced39d86586))
* **window:** see-through windows (layered on Windows) ([8c286b7](https://github.com/Tuntii/kilim/commit/8c286b751f791fdc15ad65316b40aea361a07720))

### Bug Fixes

* **paint:** bounded paint caches, gradient variables, layered device loss ([b0c6f39](https://github.com/Tuntii/kilim/commit/b0c6f39fe7bc970c1685becfc28656d1c46fc650))

## [0.11.0](https://github.com/Tuntii/kilim/compare/v0.10.0...v0.11.0) (2026-12-20)

### Features

* **css:** parts and widget() in selectors ([89013f3](https://github.com/Tuntii/kilim/commit/89013f33d4f99cabaa36d70e860e9667e8fd90a8))
* **style:** list, scrollbar, text and arrow parts ([0a9946a](https://github.com/Tuntii/kilim/commit/0a9946adcdfd17a3769e5faee9f1188754a7e0da))
* **style:** radio and tab parts ([47566b6](https://github.com/Tuntii/kilim/commit/47566b6052cb6b6b2002411dcbada9316e682bb5))
* **style:** resolve widget parts ([eb4b315](https://github.com/Tuntii/kilim/commit/eb4b315b9d76b79d38757ad925230dafb3091785))
* **style:** slider, toggle, checkbox and progress bar parts ([5bd7312](https://github.com/Tuntii/kilim/commit/5bd731264f102a7130b9448e5eaf2dd453c524b2))

### Bug Fixes

* **style:** part rules through ancestors, widget states on items, subclasses keep parts, parts ease ([40c0957](https://github.com/Tuntii/kilim/commit/40c09574617f90ead3b82c4fc4157046509f6f8d))
* **style:** widget() only where it can work, row padding 0, safe odd part sizes ([d53f538](https://github.com/Tuntii/kilim/commit/d53f53856af84e514d0174c25de7a6292a2b9f33))

### Performance

* **style:** parts cost nothing on widgets without them ([d30d096](https://github.com/Tuntii/kilim/commit/d30d09687b31d0330b8ce089204f75a29d83a5d1))

## [0.10.0](https://github.com/Tuntii/kilim/compare/v0.9.0...v0.10.0) (2026-12-20)

### Features

* **canvas:** stroke width and soft shadows ([cb21215](https://github.com/Tuntii/kilim/commit/cb2121523160235d4f084589186266992940942f))
* **css:** border-width, border, shadow and transition ([f46c7b4](https://github.com/Tuntii/kilim/commit/f46c7b48d259495c9993796b31d93d673f0f26b2))
* **report:** queue only what the receiver takes ([221b144](https://github.com/Tuntii/kilim/commit/221b144aac7dd5ebd67b9861086352ee808a636f))
* **report:** record development errors in a local queue ([45ecc24](https://github.com/Tuntii/kilim/commit/45ecc242d75202031b1887a8d055e0565b8d3413))
* **report:** report stylesheet errors, platform failures and misuse ([c52e2b3](https://github.com/Tuntii/kilim/commit/c52e2b36cec7bc92030e64d41854abb2c6fe19c3))
* **report:** send queued reports after the window closes ([ffb9abb](https://github.com/Tuntii/kilim/commit/ffb9abb47ab24225ca50bb98b8323f750d34421b))
* **report:** send to bug.kilim.tuntii.com ([421a3a5](https://github.com/Tuntii/kilim/commit/421a3a5ef6c10e9e499ec9ee560820eef71385da))
* **style:** colour transitions ([a337420](https://github.com/Tuntii/kilim/commit/a3374200062595cb260d047d495ba2a0be344e50))
* **style:** widgets draw border widths and shadows ([325b7e1](https://github.com/Tuntii/kilim/commit/325b7e18c5d4b0ceb54f1be702cb8717e0c5de7b))

### Bug Fixes

* **report:** no panic from the send, parallel tasks still compile, nothing in release builds ([381f557](https://github.com/Tuntii/kilim/commit/381f557759eb246f3ce9984862127b6642624429))
* **style:** no fade for moved or reshown widgets, end transitions while hidden, accept transition all ([b315f15](https://github.com/Tuntii/kilim/commit/b315f15d6a04b30805208ab1967b954316771a20))

## [0.9.0](https://github.com/Tuntii/kilim/compare/v0.8.1...v0.9.0) (2026-12-20)

### Features

* **css:** bare-name variables, darker/lighter, // comments ([4989beb](https://github.com/Tuntii/kilim/commit/4989bebe1c4ae504d498c897bd20281a56a1f1ca))
* **css:** indented stylesheet form ([3402917](https://github.com/Tuntii/kilim/commit/3402917e6a61b9a41600ba77337a4af3a43226c6))
* **css:** selectors, light/dark blocks, variables, inline styles ([ab7bcca](https://github.com/Tuntii/kilim/commit/ab7bcca8fe907aa3f36800d2616859193f66ce77))
* **css:** values, colours, var/mix/calc, positioned errors ([aaba2cb](https://github.com/Tuntii/kilim/commit/aaba2cb9432bb80b2d204113444ccfb9762e4423))
* rounded rects on every canvas, and rounded widgets ([2073e28](https://github.com/Tuntii/kilim/commit/2073e28b9a4589b2996ae4c188c4fc27627b2e35))
* slider and progress bar ([998f78c](https://github.com/Tuntii/kilim/commit/998f78cf67443cc59c99c31e2a4c2fe56072aa14))
* **style:** Ui resolves styles before layout; stylesheet on Ui and Window ([3dc28d4](https://github.com/Tuntii/kilim/commit/3dc28d49b9a9a18b68eb80cbeb31d4d022e28c2b))
* **style:** widget ids, classes and states; a styler with cascade, inheritance and interning ([b303296](https://github.com/Tuntii/kilim/commit/b303296f7378a40a7286cdf9eb0f49afe8572abe))
* toggle, radio group, tabs, panel, primary buttons, colour helpers ([41b73a9](https://github.com/Tuntii/kilim/commit/41b73a93f31551c2f7842edf6b30e8e5e46ca7d8))

### Bug Fixes

* **css:** bound nested selector lists, keep multi-line CSS meaning, blank-line indents ([83b3512](https://github.com/Tuntii/kilim/commit/83b351275513e89d4469080780437235eec4b343))
* **style:** local container hover, overlays follow their owner, clearer parse errors ([bb79804](https://github.com/Tuntii/kilim/commit/bb7980467173ea5efa339cc4caa83d2d08ef76ab))
* **style:** restyle hidden pages and reused modals, derived variables, keyboard :checked, parser limits ([5a8d2fc](https://github.com/Tuntii/kilim/commit/5a8d2fc27289511e145a04e450eb2e68a3834e9f))

## [0.8.1](https://github.com/Tuntii/kilim/compare/v0.8.0...v0.8.1) (2026-12-19)

### Bug Fixes

* **x11:** keep the canvas's font in step with Cairo's after pop_clip ([30dc0fe](https://github.com/Tuntii/kilim/commit/30dc0fea738e212d8895f6c702e3d71f19dd076d))

## [0.8.0](https://github.com/Tuntii/kilim/compare/v0.7.0...v0.8.0) (2026-12-19)

### Features

* font sizes and weights in Canvas on every backend ([151e09a](https://github.com/Tuntii/kilim/commit/151e09a0988e2261a7a3457b2ad2982cc1f08331))
* Image.from_jpeg, a baseline JPEG decoder in iyi ([c3612bc](https://github.com/Tuntii/kilim/commit/c3612bcd1268ba77f8d860eae818e23a19938896))
* mark the list row under the pointer ([54be248](https://github.com/Tuntii/kilim/commit/54be248d5e2da4eecd590c3e4e7abe95bf17e13f))

### Bug Fixes

* JPEG reading never panics on a cut or damaged file ([b488ca9](https://github.com/Tuntii/kilim/commit/b488ca9f4bcad507c1caf9143b469d003c7e2d06))
* **jpeg:** refuse a DC prediction past 11 bits, clamp IDCT sums as floats ([80dda79](https://github.com/Tuntii/kilim/commit/80dda79ee62734481f8a6fcc3b582aa2f8d96023))

## [0.7.0](https://github.com/Tuntii/kilim/compare/v0.6.1...v0.7.0) (2026-12-18)

### Features

* images: `Canvas#draw_image` on every backend and an ImageView ([74284b6](https://github.com/Tuntii/kilim/commit/74284b6fb4b76a6b1b5a10c4881b6c61651716cd))
* light and dark palettes, and the system's dark mode setting ([30c2d12](https://github.com/Tuntii/kilim/commit/30c2d129508e6e1f9cd3959b533d688a59b27115))

### Bug Fixes

* keep the registry binding out of win32.iyi ([efacdd7](https://github.com/Tuntii/kilim/commit/efacdd72a014f538eaf2c9abc7c8503e997507b6))

## [0.6.1](https://github.com/Tuntii/kilim/compare/v0.6.0...v0.6.1) (2026-12-18)

### Bug Fixes

* **macos:** pass and return CGRect the x86-64 way ([6552004](https://github.com/Tuntii/kilim/commit/655200457ebeecd2a6a73e8b4a3ab8bfba62dfdb))
