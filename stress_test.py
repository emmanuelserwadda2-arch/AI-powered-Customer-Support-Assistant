
import os
import re
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

CUSTOMER_COUNT = 1000
MAX_WORKERS = 100

PRODUCTS = [
    "broiler chickens",
    "yoghurt",
    "coffee",
    "piglets",
    "mature pigs",
    "pork",
]


def simulate_customer(index, bot, order_manager):
    start_time = time.perf_counter()

    customer_id = f"customer_{index}"
    customer_name = f"Customer {index}"
    contact = f"077{index:07d}"
    quantity = (index % 20) + 1

    product = PRODUCTS[index % len(PRODUCTS)]

    fulfilment = "delivery" if index % 2 == 0 else "pickup"
    location = f"Test Location {index}" if fulfilment == "delivery" else None

    try:
        responses = []

        responses.append(
            bot.handle_message(
                customer_id,
                f"I want {quantity} {product}"
            )
        )

        responses.append(
            bot.handle_message(customer_id, customer_name)
        )

        responses.append(
            bot.handle_message(customer_id, contact)
        )

        responses.append(
            bot.handle_message(customer_id, fulfilment)
        )

        if fulfilment == "delivery":
            responses.append(
                bot.handle_message(customer_id, location)
            )

        final_response = responses[-1]

        match = re.search(
            r"Order reference:\s*(GMD-[A-F0-9]+)",
            final_response
        )

        if not match:
            return {
                "success": False,
                "error": f"Order reference missing for {customer_id}"
            }

        order_id = match.group(1)
        saved_order = order_manager.get_order(order_id)

        if saved_order is None:
            return {
                "success": False,
                "error": f"Order not found: {order_id}"
            }

        expected = {
          "product": bot.PRODUCTS[product],
            "quantity": quantity,
            "customer_name": customer_name,
            "customer_contact": contact,
            "fulfilment": fulfilment,
            "delivery_location": location,
            "status": "pending_confirmation",
        }

        for field, expected_value in expected.items():
            if saved_order[field] != expected_value:
                return {
                    "success": False,
                    "error": (
                        f"Data mismatch for {customer_id}: "
                        f"{field}"
                    )
                }

        return {
            "success": True,
            "order_id": order_id,
            "duration": time.perf_counter() - start_time
        }

    except Exception as error:
        return {
            "success": False,
            "error": f"{customer_id}: {error}"
        }


def main():

    with tempfile.TemporaryDirectory(
        prefix="gmd_stress_"
    ) as temp_directory:

        os.environ["GMD_DATABASE_NAME"] = os.path.join(
            temp_directory,
            "stress_test.db"
        )

        # Import after configuring the isolated database.
        from database import initialize_database
        from order_manager import OrderManager
        from order_conversation import OrderConversation

        initialize_database()

        order_manager = OrderManager()
        bot = OrderConversation(order_manager)

        print("=" * 50)
        print("GMD MIXED FARM - CONCURRENT ORDER STRESS TEST")
        print("=" * 50)

        print(f"Customers: {CUSTOMER_COUNT}")
        print(f"Worker threads: {MAX_WORKERS}")
        print("Starting test...\n")

        start_time = time.perf_counter()

        with ThreadPoolExecutor(
            max_workers=MAX_WORKERS
        ) as executor:

            results = list(
                executor.map(
                    lambda index: simulate_customer(
                        index,
                        bot,
                        order_manager
                    ),
                    range(CUSTOMER_COUNT)
                )
            )

        total_time = time.perf_counter() - start_time

        successful = [
            result for result in results
            if result["success"]
        ]

        failed = [
            result for result in results
            if not result["success"]
        ]

        order_ids = [
            result["order_id"] for result in successful
        ]

        unique_order_ids = set(order_ids)

        durations = [
            result["duration"] for result in successful
        ]

        print("\n========== TEST RESULTS ==========")

        print(f"Customers simulated: {CUSTOMER_COUNT}")
        print(f"Successful orders: {len(successful)}")
        print(f"Failed orders: {len(failed)}")
        print(f"Unique order references: {len(unique_order_ids)}")
        print(f"Duplicate references: {len(order_ids) - len(unique_order_ids)}")

        print(f"Total execution time: {total_time:.2f} seconds")

        if durations:
            print(
                f"Average customer completion time: "
                f"{sum(durations) / len(durations):.4f} seconds"
            )

            print(
                f"Maximum customer completion time: "
                f"{max(durations):.4f} seconds"
            )

        print(
            f"Throughput: "
            f"{len(successful) / total_time:.2f} orders/second"
        )

        print(
            f"Remaining active sessions: {len(bot.sessions)}"
        )

        print("\n========== FAILED TESTS ==========")

        for failure in failed[:10]:
            print(failure["error"])

        print("\n========== FINAL VERDICT ==========")

        passed = (
            len(successful) == CUSTOMER_COUNT
            and len(unique_order_ids) == CUSTOMER_COUNT
            and len(bot.sessions) == 0
        )

        print(
            "PASS: All customers completed successfully."
            if passed
            else "FAIL: Some customers or orders did not pass validation."
        )


if __name__ == "__main__":
    main()
