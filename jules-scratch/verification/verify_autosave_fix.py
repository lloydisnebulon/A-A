import asyncio
from playwright.async_api import async_playwright, expect
import pathlib

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Get the absolute path to the HTML file
        html_file_path = str(pathlib.Path('./army_builder_utf8.html').resolve())

        # 1. Go to the local HTML file
        await page.goto(f"file://{html_file_path}")

        # 2. Upload the units JSON file to load unit data
        units_json_path = str(pathlib.Path('./jules-scratch/verification/units.json').resolve())
        await page.set_input_files('#fileInput', units_json_path)

        # 3. Wait for the "Tiger I" unit to appear in the available list
        tiger_unit_card = page.locator('.unit-card', has_text='Tiger I')
        await expect(tiger_unit_card).to_be_visible()

        # 4. Add the Tiger I to "Hær A"
        await tiger_unit_card.get_by_role('button', name='Legg til i hær').click()
        await page.locator('.add-menu.open').get_by_role('button', name='Hær A').click()

        # 5. Verify the unit was added and the sum is correct
        army_a_sum = page.locator('#sum-A')
        await expect(army_a_sum).to_have_text('22')

        # 6. Reload the page to trigger the autosave restoration
        await page.reload()

        # 7. After reload, we must re-upload the file so that the `UNITS` array
        # is populated before `restoreAutosave` is called.
        await page.set_input_files('#fileInput', units_json_path)

        # 8. Wait for the available units list to be rendered again. This confirms
        # that loadUnits() has been called, which in turn calls restoreAutosave().
        await expect(page.locator('.unit-card', has_text='Tiger I')).to_be_visible()

        # 9. Verify that the army state is restored from localStorage.
        # The sum should be automatically updated to 22 after restoration.
        await expect(army_a_sum).to_have_text('22')

        # 10. Take a screenshot to visually confirm the restored state
        screenshot_path = 'jules-scratch/verification/verification.png'
        await page.screenshot(path=screenshot_path)
        print(f"Screenshot saved to {screenshot_path}")

        await browser.close()

if __name__ == '__main__':
    asyncio.run(main())